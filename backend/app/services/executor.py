from __future__ import annotations

import inspect
import time
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from app.algorithms.base import TraceInvariantError
from app.algorithms.registry import AlgorithmSpec
from app.core.errors import ApiError
from app.schemas.run import RunResponse
from app.schemas.step import CodeBlock, EventType, Step


def _params_of(fn: Callable[..., Any]) -> set[str]:
    return set(inspect.signature(fn).parameters)


def execute(spec: AlgorithmSpec, params: BaseModel, max_steps: int = 2000) -> RunResponse:
    """跑一次算法，返回可以直接发给前端的完整帧序列。"""
    # 数组类算法从 params 里取 items；栈/队列没有这个字段
    raw = getattr(params, "items", None)
    items = list(raw) if isinstance(raw, list) else []
    tracer = spec.make_tracer(spec.fn, items, max_steps)

    started = time.perf_counter()
    try:
        # 参数模型里除了 items 之外的字段，作为关键字参数传给算法
        # （二分查找的 target、栈的 text、队列的 n/k）。
        extra = params.model_dump(exclude={"items"})
        # 节点类算法（链表/树/堆）需要原始那列值；按签名决定是否传，
        # 而不是猜——否则 binary_search 会收到一个它没有的 values 参数。
        kwargs = dict(extra)
        if isinstance(raw, list) and raw and "values" in _params_of(spec.fn):
            kwargs["values"] = items
        spec.fn(items, tracer, **kwargs)
    except TraceInvariantError as exc:
        # 追踪逻辑自身出错，属于程序缺陷：不能把半截数据发出去
        raise ApiError(str(exc), code="TRACE_INVARIANT", status_code=500) from exc
    duration_ms = (time.perf_counter() - started) * 1000

    steps = tracer.steps
    if not steps:
        raise ApiError("算法没有产生任何步骤", code="EMPTY_TRACE", status_code=500)

    # 不变量 I1：最后一帧必须是 DONE（截断或异常收尾时补一帧）
    if steps[-1].event_type is not EventType.DONE:
        steps.append(
            Step(
                step=len(steps) + 1,
                event_type=EventType.DONE,
                code_line=steps[-1].code_line,
                description="执行结束",
                state=tracer._state(),  # noqa: SLF001 - 同包内部协作
                highlights=[],
                variables={},
            )
        )

    return RunResponse(
        slug=spec.slug,
        filename=spec.filename,
        code=CodeBlock(lines=tracer.code_lines),
        steps=steps,
        result=_result_of(params, items),
        total_steps=len(steps),
        truncated=tracer.truncated,
        duration_ms=round(duration_ms, 2),
    )


def _result_of(params: BaseModel, items: list[Any]) -> dict[str, Any]:
    """结果按算法自己的参数形状返回，而不是统一塞一个 items。"""
    payload = params.model_dump()
    if items:
        payload["items"] = items
    return payload