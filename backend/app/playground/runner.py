"""父进程侧的调用：起子进程、喂代码、收 JSON。

为什么要单独一个进程，而不是在 uvicorn 的线程里直接 exec：
1. `sys.settrace` 拦不住 C 层的阻塞（`time.sleep(100)`、`sum(range(10**9))`），
   只有进程能被打断。
2. 内存上限（RLIMIT_AS）只能对子进程设，设在自己身上会把整个服务拖死。
3. 用户代码把解释器搞崩（栈溢出、C 扩展里崩溃）时，死的是子进程，不是服务。

代价是每次执行多 ~80ms 的进程启动开销。对"点一下运行"的交互来说可以接受。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[2]

# 子进程只该看到跑 Python 必需的环境，父进程的配置（数据库地址、密钥）不能漏过去
_DROP_PREFIXES = ("ALGOLENS_", "RENDER_", "DATABASE_", "AWS_", "SECRET", "TOKEN")

# 子进程启动 + JSON 序列化的余量：真正的中断由子进程自己的 deadline 负责，
# 这一层只兜"卡在 C 代码里"的情况。
_STARTUP_GRACE = 1.5


class RunnerResult(dict):
    """成功时 {"ok": True, "result": {...}}；失败时 {"ok": False, "kind": ..., "message": ...}"""


def _child_env() -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(_DROP_PREFIXES)
    }
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env["PYTHONPATH"] = str(BACKEND_ROOT)
    env.pop("PYTHONSTARTUP", None)
    return env


def run_user_code(code: str, max_steps: int, timeout_ms: int) -> RunnerResult:
    payload = json.dumps(
        {"code": code, "max_steps": max_steps, "timeout_ms": timeout_ms},
        ensure_ascii=False,
    ).encode("utf-8")

    started = time.perf_counter()
    try:
        proc = subprocess.run(  # noqa: S603 - 参数是固定的，只有 stdin 是数据
            [sys.executable, "-m", "app.playground.child"],
            input=payload,
            cwd=str(BACKEND_ROOT),
            env=_child_env(),
            capture_output=True,
            timeout=timeout_ms / 1000.0 + _STARTUP_GRACE,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return RunnerResult(
            ok=False,
            kind="timeout",
            message="执行超时，已中止（可能是死循环，或卡在了解释器打断不了的地方）",
            elapsed_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except OSError as exc:
        return RunnerResult(ok=False, kind="spawn", message=f"无法启动执行环境：{exc}")

    stdout = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")

    try:
        payload_out = json.loads(stdout)
    except json.JSONDecodeError:
        return RunnerResult(
            ok=False,
            kind="crash",
            message="执行进程异常退出（可能是内存超限或被系统终止）",
            detail=(stderr or stdout)[-600:],
        )

    if "fatal" in payload_out:
        return RunnerResult(
            ok=False,
            kind="crash",
            message="执行环境出错",
            detail=str(payload_out["fatal"])[-600:],
        )

    payload_out["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 2)
    return RunnerResult(ok=True, result=payload_out)


def stats() -> dict[str, Any]:
    """给运维/测试用的一点点自检信息。"""
    return {"python": sys.version.split()[0], "backend_root": str(BACKEND_ROOT)}
