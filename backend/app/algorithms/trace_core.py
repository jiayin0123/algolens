"""执行记录器的公共部分。

三种形态（数组 / 栈 / 队列）共享同一套"取行号 + 截断 + 常亮高亮"的机制，
差别只在 state 怎么写。所以把机制抽成 TraceCore，各自只实现 _state()。
"""

from __future__ import annotations

import inspect
import sys
import textwrap
from collections.abc import Callable
from typing import Any

from app.schemas.step import EventType, Highlight, Step


class TraceInvariantError(RuntimeError):
    """记录到的状态与算法实际状态不一致——说明追踪逻辑本身错了，必须中断。"""


class TraceCore:
    def __init__(self, fn: Callable[..., Any], max_steps: int = 2000) -> None:
        self._fn = fn
        self._max_steps = max_steps
        self.steps: list[Step] = []
        self.truncated = False
        self._pinned: list[Highlight] = []

        source_lines, first_line = inspect.getsourcelines(fn)
        self.code_lines = textwrap.dedent("".join(source_lines)).splitlines()
        self._first_line = first_line

    # ── 子类必须实现 ────────────────────────────────────────
    def _state(self):  # noqa: ANN201 - 由子类返回具体的 State 模型
        raise NotImplementedError

    # ── 公共机制 ────────────────────────────────────────────
    def _here(self) -> int:
        """调用者所在行（相对 code_lines 的 1 起偏移）。

        frame 0 = _here，frame 1 = 公开方法，frame 2 = 算法函数体。
        因此每个公开方法必须直接调用本方法。
        """
        return sys._getframe(2).f_lineno - self._first_line + 1

    def _emit(
        self,
        event_type: EventType,
        code_line: int,
        description: str,
        highlights: list[Highlight],
        variables: dict[str, Any],
    ) -> None:
        if len(self.steps) >= self._max_steps:
            self.truncated = True
            return

        self.steps.append(
            Step(
                step=len(self.steps) + 1,
                event_type=event_type,
                code_line=code_line,
                description=description,
                state=self._state(),
                highlights=highlights + self._pinned,
                variables=variables,
            )
        )

    def done(
        self,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        line = self._here()
        self._pinned = []
        self._emit(EventType.DONE, line, description or "执行完成", [], dict(variables))