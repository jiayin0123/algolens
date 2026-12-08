"""统一错误格式：{"error": {"code", "message", "field", "hint"}}。

前端只认这一种形状，不解析 FastAPI 默认的 detail 结构。
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError


class ApiError(Exception):
    status_code = 400
    code = "BAD_REQUEST"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        field: str | None = None,
        hint: str | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code:
            self.code = code
        if status_code:
            self.status_code = status_code
        self.field = field
        self.hint = hint


class AlgorithmNotFound(ApiError):
    status_code = 404
    code = "NOT_FOUND"


class InputInvalid(ApiError):
    status_code = 422
    code = "VALIDATION_ERROR"


def error_body(
    code: str, message: str, field: str | None = None, hint: str | None = None
) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "field": field, "hint": hint}}


def to_input_invalid(exc: ValidationError) -> InputInvalid:
    """把 pydantic 的校验错误压成一条可读的中文信息 + 字段路径。"""
    first = exc.errors()[0]
    location = ".".join(str(part) for part in first["loc"])
    field = f"params.{location}" if location else "params"

    message = first["msg"]
    if message.startswith("Value error, "):
        message = message[len("Value error, ") :]
    elif "at least" in message:
        message = "数组至少需要 2 个元素"
    elif "at most" in message:
        message = "数组最多 100 个元素"

    return InputInvalid(message, field=field, hint="检查输入后重试")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def handle_api_error(_: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_body(exc.code, exc.message, exc.field, exc.hint),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        first = exc.errors()[0]
        field = ".".join(str(part) for part in first["loc"])
        return JSONResponse(
            status_code=422,
            content=error_body("VALIDATION_ERROR", "请求格式不正确", field, "检查请求体结构"),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content=error_body(
                "INTERNAL_ERROR",
                "服务端执行出错",
                hint="这是程序缺陷，请把操作步骤反馈给维护者",
            ),
        )
