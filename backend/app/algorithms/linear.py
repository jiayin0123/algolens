"""栈 / 队列的记录器。

它们的 state 形状和数组不同：没有下标区间，只有"元素序列 + 一个活动端"。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from app.algorithms.trace_core import TraceCore, TraceInvariantError
from app.schemas.step import Cell, EventType, Highlight, HighlightKind, QueueState, StackState


class StackTracer(TraceCore):
    """栈：后进先出，只有栈顶是活动位置。"""

    def __init__(self, fn: Callable[..., Any], max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        # 由算法在 init 时绑定，这样 state 能反映真实内容
        self.items: list[Cell] = []

    def _state(self) -> StackState:
        return StackState(items=list(self.items), top=len(self.items) - 1)

    def __len__(self) -> int:
        """算法里用 len(trace) 判断空栈，避免直接碰 trace.items（那不是一次追踪调用）。"""
        return len(self.items)

    def init(self, description: str | None = None, **variables: Any) -> None:
        line = self._here()
        self._emit(EventType.INIT, line, description or "空栈，等待第一个元素", [], dict(variables))

    def push(self, value: Cell, description: str | None = None, **variables: Any) -> None:
        line = self._here()
        self.items.append(value)
        self._emit(
            EventType.PUSH,
            line,
            description or f"把 {value} 压入栈顶",
            [Highlight(target=f"stack[{len(self.items) - 1}]", kind=HighlightKind.ACTIVE)],
            dict(variables),
        )

    def pop(self, description: str | None = None, **variables: Any) -> Cell:
        """弹出并返回栈顶。调用时栈不能为空。"""
        line = self._here()
        if not self.items:
            raise TraceInvariantError("空栈不能 pop")
        value = self.items.pop()
        self._emit(
            EventType.POP,
            line,
            description or f"从栈顶弹出 {value}",
            [Highlight(target="stack[top]", kind=HighlightKind.SWAP)],
            dict(variables),
        )
        return value

    def peek(self, description: str | None = None, **variables: Any) -> Cell:
        line = self._here()
        if not self.items:
            raise TraceInvariantError("空栈没有栈顶")
        value = self.items[-1]
        self._emit(
            EventType.PEEK,
            line,
            description or f"查看栈顶：{value}",
            [Highlight(target=f"stack[{len(self.items) - 1}]", kind=HighlightKind.PIVOT)],
            dict(variables),
        )
        return value


class QueueTracer(TraceCore):
    """队列：先进先出，队首出、队尾进。"""

    def __init__(self, fn: Callable[..., Any], max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        self.items: list[Cell] = []

    def _state(self) -> QueueState:
        return QueueState(items=list(self.items), head=0)

    def __len__(self) -> int:
        return len(self.items)

    def init(self, description: str | None = None, **variables: Any) -> None:
        line = self._here()
        self._emit(EventType.INIT, line, description or "空队列，等待第一个元素", [], dict(variables))

    def enqueue(self, value: Cell, description: str | None = None, **variables: Any) -> None:
        line = self._here()
        self.items.append(value)
        self._emit(
            EventType.ENQUEUE,
            line,
            description or f"把 {value} 放进队尾",
            [Highlight(target=f"queue[{len(self.items) - 1}]", kind=HighlightKind.ACTIVE)],
            dict(variables),
        )

    def dequeue(self, description: str | None = None, **variables: Any) -> Cell:
        line = self._here()
        if not self.items:
            raise TraceInvariantError("空队列不能 dequeue")
        value = self.items.pop(0)
        self._emit(
            EventType.DEQUEUE,
            line,
            description or f"从队首取出 {value}",
            [Highlight(target="queue[head]", kind=HighlightKind.SWAP)],
            dict(variables),
        )
        return value

    def peek(self, description: str | None = None, **variables: Any) -> Cell:
        line = self._here()
        if not self.items:
            raise TraceInvariantError("空队列没有队首")
        value = self.items[0]
        self._emit(
            EventType.PEEK,
            line,
            description or f"查看队首：{value}",
            [Highlight(target="queue[0]", kind=HighlightKind.PIVOT)],
            dict(variables),
        )
        return value