"""自定义代码区的接口。"""

from __future__ import annotations

from fastapi import APIRouter, Request
from pydantic import ValidationError

from app.core.errors import ApiError
from app.playground import limits
from app.playground.runner import run_user_code
from app.schemas.playground import (
    PlaygroundError,
    PlaygroundRequest,
    PlaygroundResponse,
    PlaygroundStep,
)

router = APIRouter()


def _client_of(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/playground/run", response_model=PlaygroundResponse, tags=["playground"])
def run_playground(body: PlaygroundRequest, request: Request) -> PlaygroundResponse:
    """执行用户写的 Python，返回逐帧快照。

    语义上这是"编译区"：代码先被编译成 code object，再逐行执行，
    每执行一行就记一帧（行号 + 调用栈 + 该画的数据 + 输出）。

    和算法接口的区别：这里的失败是**预期之内**的（语法错、除零、死循环），
    所以用 200 + error 字段返回，让前端用同一套渲染路径显示，
    而不是让网络层去区分"是用户的错还是服务的错"。
    """
    try:
        limits.acquire(_client_of(request))
    except limits.Busy:
        raise ApiError(
            "现在有别的代码正在执行，请几秒后再试",
            code="PLAYGROUND_BUSY",
            status_code=503,
        ) from None
    except limits.RateLimited as exc:
        raise ApiError(
            f"请求太频繁，{exc.retry_after} 秒后再试",
            code="PLAYGROUND_RATE_LIMITED",
            status_code=429,
        ) from None

    try:
        outcome = run_user_code(body.code, body.options.max_steps, body.options.timeout_ms)
    finally:
        limits.release()

    code_lines = body.code.splitlines() or [""]

    if not outcome.get("ok"):
        return PlaygroundResponse(
            code_lines=code_lines,
            steps=[],
            total_steps=0,
            truncated=False,
            duration_ms=float(outcome.get("elapsed_ms", 0.0)),
            output=[],
            error=PlaygroundError(
                type="Timeout" if outcome.get("kind") == "timeout" else "RunnerError",
                message=str(outcome.get("message", "执行失败")),
                detail=outcome.get("detail"),
            ),
        )

    raw = outcome["result"]
    try:
        steps = [PlaygroundStep.model_validate(item) for item in raw["steps"]]
    except (ValidationError, KeyError) as exc:
        # 子进程和协议对不上属于程序缺陷，不能把半截数据发出去
        raise ApiError(
            "执行结果格式不正确",
            code="PLAYGROUND_PROTOCOL",
            status_code=500,
            hint="这是程序缺陷，请把刚才的代码反馈给维护者",
        ) from exc

    error = raw.get("error")
    return PlaygroundResponse(
        code_lines=raw.get("code_lines", code_lines),
        steps=steps,
        total_steps=len(steps),
        truncated=bool(raw.get("truncated")),
        duration_ms=float(raw.get("duration_ms", outcome.get("elapsed_ms", 0.0))),
        output=raw.get("output", []),
        error=PlaygroundError.model_validate(error) if error else None,
        auto_call=raw.get("auto_call"),
    )
