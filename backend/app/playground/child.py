"""子进程入口。

父进程把请求 JSON 从 stdin 喂进来，这里跑一遍用户代码，
把结果 JSON 从 stdout 吐回去。**stdout 是协议通道**，所以用户代码的
print 必须在此之前就被重定向走（见 recorder.Recorder.run）。
"""

from __future__ import annotations

import json
import sys


def _limit_memory() -> None:
    """POSIX 上给子进程设一道内存上限。

    Windows 没有 resource 模块，跳过——本地开发用超时兜底，
    线上（Linux 容器）靠这一行防止 `[0] * 10**9` 把整台机器拖垮。
    """
    try:
        import resource  # noqa: PLC0415
    except ImportError:
        return
    # 256MB：够画一份 48×48 的表，又不至于和父进程一起把免费实例的 512MB 挤爆
    limit = 256 * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (ValueError, OSError):
        # 容器里可能不允许调整，不是致命错误
        pass


def main() -> None:
    from app.playground.recorder import record  # noqa: PLC0415 - 放在限制之后导入

    raw = sys.stdin.buffer.read()
    payload = json.loads(raw.decode("utf-8"))
    result = record(
        str(payload.get("code", "")),
        int(payload.get("max_steps", 400)),
        int(payload.get("timeout_ms", 4000)),
    )
    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    sys.stdout.flush()


if __name__ == "__main__":
    _limit_memory()
    try:
        main()
    except BaseException as exc:  # noqa: BLE001 - 子进程不能把 traceback 打到 stdout 上
        sys.stdout.write(json.dumps({"fatal": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False))
        sys.stdout.flush()
        raise SystemExit(1) from exc
