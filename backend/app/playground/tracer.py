"""把仓库里那套 `trace.*` 埋点翻译成 playground 的高亮。

为什么要这个：作者手里最容易拿到的"可改代码"就是算法页那段源码，
而它是带埋点的（`trace.compare(j, hi, i=i)`）。如果 playground 不认识 `trace`，
粘贴过去只会 `NameError`——用户会觉得"自定义是假的"。

所以这里提供一个同名同签名的 Tracer：
- 认识的方法按语义映射成 HighlightKind（compare / swap / pivot / sorted / active）
- `focus(lo, hi)` 映射成数组舞台的处理区间
- 不认识的方法一律当"没点名"处理，不抛异常——粘贴过来的代码不该因为
  多调了一个方法就整段跑不起来

高亮是"下一步生效"的：`trace.compare(...)` 在行事件之后才执行，
所以它记录的动作会挂到紧随其后的那一帧上。
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

MAX_PENDING = 24


def _flatten(args: Iterable[Any]) -> list[int]:
    indices: list[int] = []
    for arg in args:
        if isinstance(arg, bool):
            continue
        if isinstance(arg, int):
            indices.append(arg)
        elif isinstance(arg, (list, tuple, set, frozenset, range)):
            for item in arg:
                if isinstance(item, int) and not isinstance(item, bool):
                    indices.append(item)
    return indices


class Tracer:
    """算法页用的那套 Tracer 的替身。"""

    # 一轮执行里创建的所有实例（用户可能自己 new，也可能是我们注入的 trace）
    registry: list[Tracer] = []

    def __init__(self) -> None:
        self.pending: list[dict[str, str]] = []
        self.span: tuple[int, int] | None = None
        Tracer.registry.append(self)

    # ── 内部 ────────────────────────────────────────────────
    def _mark(self, indices: Iterable[Any], kind: str) -> None:
        if len(self.pending) >= MAX_PENDING:
            return
        for index in _flatten(indices):
            if len(self.pending) >= MAX_PENDING:
                return
            self.pending.append({"target": f"array[{index}]", "kind": kind})

    def take(self) -> tuple[list[dict[str, str]], tuple[int, int] | None]:
        """取走自上一帧以来记录的高亮与区间。"""
        highlights, self.pending = self.pending, []
        span, self.span = self.span, None
        return highlights, span

    # ── 与仓库 Tracer 同名的方法 ─────────────────────────────
    def init(self, description: str | None = None, **variables: Any) -> None:
        return None

    def compare(self, *indices: Any, **variables: Any) -> None:
        self._mark(indices, "compare")

    def compare_key(self, index: Any, *rest: Any, **variables: Any) -> None:
        self._mark([index], "compare")

    def compare_aux(self, index: Any, *rest: Any, **variables: Any) -> None:
        self._mark([index], "compare")

    def swap(self, *indices: Any, **variables: Any) -> None:
        self._mark(indices, "swap")

    def pivot(self, index: Any, *rest: Any, **variables: Any) -> None:
        self._mark([index], "pivot")

    def select(self, index: Any, *rest: Any, **variables: Any) -> None:
        self._mark([index], "pivot")

    def probe(self, index: Any, *rest: Any, **variables: Any) -> None:
        self._mark([index], "compare")

    def write(self, index: Any, value: Any = None, **variables: Any) -> None:
        self._mark([index], "active")

    def place(self, index: Any, value: Any = None, **variables: Any) -> None:
        self._mark([index], "active")

    def shift(self, src: Any, dst: Any, **variables: Any) -> None:
        self._mark([src, dst], "active")

    def copied(self, src: Any, dst: Any, **variables: Any) -> None:
        self._mark([src, dst], "active")

    def focus(self, start: Any, end: Any, **variables: Any) -> None:
        try:
            self.span = (int(start), int(end))
        except (TypeError, ValueError):
            self.span = None

    def mark(self, indices: Any = None, **variables: Any) -> None:
        self._mark(indices if indices is not None else (), "sorted")

    def done(self, marks: Any = None, **variables: Any) -> None:
        self._mark(marks if marks is not None else (), "sorted")

    def found(self, index: Any = None, **variables: Any) -> None:
        self._mark([index] if index is not None else (), "sorted")

    def missed(self, target: Any = None, **variables: Any) -> None:
        return None

    # ── 兜底：不认识的埋点不报错 ─────────────────────────────
    def __getattr__(self, name: str):  # noqa: ANN401
        if name.startswith("__"):
            raise AttributeError(name)

        def _generic(*args: Any, **variables: Any) -> None:
            self._mark([arg for arg in args if isinstance(arg, int)], "active")

        return _generic


def reset() -> None:
    Tracer.registry.clear()


def take_all() -> tuple[list[dict[str, str]], tuple[int, int] | None]:
    """把本轮所有 Tracer 实例的待处理动作合并起来。"""
    highlights: list[dict[str, str]] = []
    span: tuple[int, int] | None = None
    for tracer in Tracer.registry:
        got, got_span = tracer.take()
        highlights.extend(got)
        if got_span is not None:
            span = got_span
    return highlights[:MAX_PENDING], span
