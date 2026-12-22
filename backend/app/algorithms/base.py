"""算法执行与步骤记录的基础设施。

核心约定：**行号只能来自执行栈**，算法代码里不允许出现任何手写的行号。
见 docs/ARCHITECTURE.md §13 的五层防御。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.algorithms.trace_core import TraceCore, TraceInvariantError
from app.schemas.step import (
    ArrayState,
    Cell,
    EventType,
    Highlight,
    HighlightKind,
    array_highlights,
)

__all__ = [
    "ArrayParams",
    "BinarySearchParams",
    "BracketParams",
    "GraphParams",
    "HeapParams",
    "JosephusParams",
    "PermutationParams",
    "RedBlackParams",
    "SequenceParams",
    "Tracer",
    "TraceInvariantError",
    "UniqueSequenceParams",
]


class Tracer(TraceCore):
    """把数组类算法的执行过程记录成 Step 序列。

    每个公开方法都会读取**调用它的那一行**的源码行号，
    所以算法里不需要、也不允许手写 code_line。
    """

    def __init__(self, fn: Callable[..., Any], items: list[int], max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        self._items = items
        self._last_items: list[Any] | None = None
        # 递归类算法当前的关注区间；None 表示整个数组
        self._span: tuple[int, int] | None = None
        # 辅助数组（归并排序）；第一次复制时才绑定，避免一开始就显示一排 0
        self._aux: list[Any] | None = None

    # ── state ──────────────────────────────────────────────
    def _state(self) -> ArrayState:
        return ArrayState(
            items=list(self._items),
            span=self._span,
            aux=list(self._aux) if self._aux is not None else None,
        )

    def _emit(  # type: ignore[override]
        self,
        event_type: EventType,
        code_line: int,
        description: str,
        highlights: list[Highlight],
        variables: dict[str, Any],
    ) -> None:
        super()._emit(event_type, code_line, description, highlights, variables)
        # 交换自检需要"上一帧的数组"，所以每帧后都留一份
        self._last_items = list(self._items)

    # ── 公开 API（算法只能调用这些）─────────────────────────
    def init(self, description: str | None = None, **variables: Any) -> None:
        line = self._here()
        n = len(self._items)
        self._emit(
            EventType.INIT,
            line,
            description or f"初始数组，共 {n} 个元素",
            [],
            {"n": n} | variables,
        )

    def compare(
        self, first: int, second: int, description: str | None = None, **variables: Any
    ) -> None:
        """参数名刻意不叫 i/j：否则会与算法里的同名循环变量混淆。

        变量面板只展示算法自己传进来的东西（i=..., j=...），追踪器不臆造变量。
        """
        line = self._here()
        left, right = self._items[first], self._items[second]
        self._emit(
            EventType.COMPARE,
            line,
            description or f"比较 a[{first}] = {left} 与 a[{second}] = {right}",
            array_highlights([first, second], HighlightKind.COMPARE),
            dict(variables),
        )

    def swap(
        self, first: int, second: int, description: str | None = None, **variables: Any
    ) -> None:
        line = self._here()

        # 自检（不变量 I6）：调用前这两个位置必须真的完成了交换
        if self._last_items is not None:
            expected = list(self._last_items)
            expected[first], expected[second] = expected[second], expected[first]
            if list(self._items) != expected:
                raise TraceInvariantError(
                    f"a[{first}] 与 a[{second}] 并未发生交换，但记录了 swap 步骤——追踪与算法不一致"
                )
            left, right = self._last_items[first], self._last_items[second]
        else:
            left, right = self._items[first], self._items[second]

        self._emit(
            EventType.SWAP,
            line,
            description or f"{left} 与 {right} 交换位置",
            array_highlights([first, second], HighlightKind.SWAP),
            dict(variables),
        )

    def select(self, index: int, description: str | None = None, **variables: Any) -> None:
        """把某个位置标记为"当前最优"（选择排序的 min、快排的 pivot）。"""
        line = self._here()
        self._emit(
            EventType.SELECT,
            line,
            description or f"把 a[{index}] = {self._items[index]} 记为当前最小值",
            [Highlight(target=f"array[{index}]", kind=HighlightKind.PIVOT)],
            dict(variables),
        )

    def compare_key(
        self, index: int, key: Cell, description: str | None = None, **variables: Any
    ) -> None:
        """比较 a[index] 与暂存值 key。

        key 已经离开数组（被抽到变量里），所以只能高亮一个位置——
        这也是插入排序和冒泡/选择在可视化上的根本差别。
        """
        line = self._here()
        value = self._items[index]
        self._emit(
            EventType.COMPARE,
            line,
            description or f"比较 a[{index}] = {value} 与 key = {key}",
            [Highlight(target=f"array[{index}]", kind=HighlightKind.COMPARE)],
            dict(variables),
        )

    def shift(self, src: int, dst: int, description: str | None = None, **variables: Any) -> None:
        """记录"把 a[src] 复制到 a[dst]"——元素右移一格。

        调用时赋值必须已经完成；这里做一次反推校验：
        除了 dst 变成 src 的旧值，数组其它位置都不该变。
        """
        line = self._here()

        if self._last_items is not None:
            expected = list(self._last_items)
            expected[dst] = self._last_items[src]
            if list(self._items) != expected:
                raise TraceInvariantError(
                    f"a[{dst}] 并未变成 a[{src}] 的旧值，但记录了 shift 步骤——追踪与算法不一致"
                )
            moved = self._last_items[src]
        else:
            moved = self._items[dst]

        self._emit(
            EventType.WRITE,
            line,
            description or f"把 a[{src}] = {moved} 右移到 a[{dst}]",
            [Highlight(target=f"array[{dst}]", kind=HighlightKind.ACTIVE)],
            dict(variables),
        )

    def copied(
        self,
        start: int,
        end: int,
        source: list[Any],
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """把一段区间复制进辅助数组。第一次调用时绑定辅助数组。"""
        line = self._here()
        self._aux = source
        self._emit(
            EventType.WRITE,
            line,
            description or f"把 a[{start}..{end}] 复制到辅助数组",
            [],
            dict(variables),
        )

    def compare_aux(
        self, first: int, second: int, description: str | None = None, **variables: Any
    ) -> None:
        """比较辅助数组里的两个元素（归并时比较两个队首）。"""
        line = self._here()
        if self._aux is None:
            raise TraceInvariantError("还没有绑定辅助数组，无法比较 aux")
        left, right = self._aux[first], self._aux[second]
        self._emit(
            EventType.COMPARE,
            line,
            description or f"比较 aux[{first}] = {left} 与 aux[{second}] = {right}",
            [
                Highlight(target=f"aux[{first}]", kind=HighlightKind.COMPARE),
                Highlight(target=f"aux[{second}]", kind=HighlightKind.COMPARE),
            ],
            dict(variables),
        )

    def write(self, index: int, value: Cell, description: str | None = None, **variables: Any) -> None:
        """把某个值写进主数组（归并从辅助数组取回时用）。"""
        line = self._here()
        self._write_at(line, index, value, description or f"把 {value} 写入 a[{index}]", variables)

    def place(self, index: int, value: Cell, description: str | None = None, **variables: Any) -> None:
        """把暂存的值写回 a[index]（插入排序的落位）。"""
        line = self._here()
        self._write_at(
            line, index, value, description or f"把暂存的 {value} 放回 a[{index}]", variables
        )

    def _write_at(
        self,
        line: int,
        index: int,
        value: Cell,
        description: str,
        variables: dict[str, Any],
    ) -> None:
        if self._items[index] != value:
            raise TraceInvariantError(
                f"a[{index}] 应该是 {value}，实际是 {self._items[index]}——追踪与算法不一致"
            )
        self._emit(
            EventType.WRITE,
            line,
            description,
            [Highlight(target=f"array[{index}]", kind=HighlightKind.ACTIVE)],
            dict(variables),
        )

    def focus(self, start: int, end: int, description: str | None = None, **variables: Any) -> None:
        """进入一个子区间（递归的一层）。之后的每一步都会带上这个区间。

        参数名不叫 lo/hi：算法会把 lo/hi 作为变量传进来，同名会冲突。
        """
        line = self._here()
        self._span = (start, end)
        self._pinned = []  # 换区间了，旧的基准不再相关
        self._emit(
            EventType.RECURSE,
            line,
            description or f"处理区间 a[{start}..{end}]",
            [],
            dict(variables),
        )

    def pivot(self, index: int, description: str | None = None, **variables: Any) -> None:
        """把某个位置标记为基准，并在后续每一步都保留这个高亮。"""
        line = self._here()
        self._pinned = [Highlight(target=f"array[{index}]", kind=HighlightKind.PIVOT)]
        self._emit(
            EventType.SELECT,
            line,
            description or f"选 a[{index}] = {self._items[index]} 作为基准",
            [],
            dict(variables),
        )

    def probe(
        self, index: int, target: Cell, description: str | None = None, **variables: Any
    ) -> None:
        """比较 a[index] 与目标值（查找类算法）。"""
        line = self._here()
        value = self._items[index]
        self._emit(
            EventType.COMPARE,
            line,
            description or f"比较 a[{index}] = {value} 与目标 {target}",
            [Highlight(target=f"array[{index}]", kind=HighlightKind.COMPARE)],
            dict(variables),
        )

    def found(
        self, index: int, target: Cell, description: str | None = None, **variables: Any
    ) -> None:
        """命中：把命中的位置标成完成色并收尾。"""
        line = self._here()
        self._span = None
        self._emit(
            EventType.DONE,
            line,
            description or f"找到目标 {target}，位于 a[{index}]",
            [Highlight(target=f"array[{index}]", kind=HighlightKind.SORTED)],
            dict(variables),
        )

    def missed(self, target: Cell, description: str | None = None, **variables: Any) -> None:
        """区间已经为空，没找到。"""
        line = self._here()
        self._span = None
        self._emit(
            EventType.DONE,
            line,
            description or f"区间已经为空，数组里没有 {target}",
            [],
            dict(variables),
        )

    def mark(
        self,
        indices: Iterable[int],
        description: str | None = None,
        **variables: Any,
    ) -> None:
        line = self._here()
        targets = list(indices)
        self._pinned = []  # 基准已经落位，不再"常亮"
        if description is None:
            description = (
                f"a[{targets[0]}] 已就位"
                if len(targets) == 1
                else f"a[{targets[0]}] 起的 {len(targets)} 个元素已就位"
            )
        self._emit(
            EventType.MARK_SORTED,
            line,
            description,
            array_highlights(targets, HighlightKind.SORTED),
            dict(variables),
        )

    def done(
        self,
        marks: Iterable[int] | None = None,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        line = self._here()
        self._span = None  # 全部完成，不再限定区间
        self._pinned = []
        self._aux = None
        highlights = array_highlights(list(marks), HighlightKind.SORTED) if marks else []
        self._emit(EventType.DONE, line, description or "排序完成", highlights, dict(variables))


class ArrayParams(BaseModel):
    """柱状图只支持正整数，取值范围是可视化能力的边界，不是随意限制。"""

    items: list[int] = Field(
        min_length=2,
        max_length=100,
        description="待排序的整数数组",
    )

    @field_validator("items")
    @classmethod
    def check_values(cls, values: list[int]) -> list[int]:
        for index, value in enumerate(values):
            if value < 1 or value > 999:
                raise ValueError(f"第 {index + 1} 个元素超出范围（1–999）：{value}")
        return values


class BinarySearchParams(ArrayParams):
    """查找类算法：除了数组，还需要一个目标值。"""

    target: int = Field(ge=1, le=999, description="要查找的值")


class BracketParams(BaseModel):
    """栈：输入是一串括号。"""

    text: str = Field(
        min_length=2,
        max_length=40,
        description="只包含 ()[]{} 的字符串",
    )

    @field_validator("text")
    @classmethod
    def check_brackets(cls, value: str) -> str:
        allowed = set("()[]{}")
        illegal = sorted(set(value) - allowed)
        if illegal:
            raise ValueError(f"只能包含括号 ()[]{{}}，发现：{''.join(illegal)}")
        return value


class JosephusParams(BaseModel):
    """队列：人数与报数间隔。"""

    n: int = Field(ge=3, le=20, description="总人数")
    k: int = Field(ge=2, le=9, description="每数到第几个淘汰")


class SequenceParams(BaseModel):
    """节点类算法（链表 / 树 / 堆）的输入：一列整数。"""

    items: list[int] = Field(
        min_length=1,
        max_length=12,
        description="待处理的一列整数",
    )

    @field_validator("items")
    @classmethod
    def check_values(cls, values: list[int]) -> list[int]:
        for index, value in enumerate(values):
            if value < 1 or value > 99:
                raise ValueError(f"第 {index + 1} 个元素超出范围（1–99）：{value}")
        return values


class UniqueSequenceParams(SequenceParams):
    """二叉搜索树要求值互不相同，否则同一侧会出现重复路径。"""

    @field_validator("items")
    @classmethod
    def check_unique(cls, values: list[int]) -> list[int]:
        if len(set(values)) != len(values):
            raise ValueError("二叉搜索树要求每个值互不相同")
        return values


class RedBlackParams(UniqueSequenceParams):
    """红黑树：建树用 items，建完后再删除 target。"""

    target: int = Field(ge=1, le=99, description="要删除的值")


class PermutationParams(UniqueSequenceParams):
    """全排列：值互不相同，规模压到 5 个以内，否则帧数会爆炸。"""

    items: list[int] = Field(min_length=2, max_length=5, description="待排列的一列互不相同的整数")


class HeapParams(SequenceParams):
    """堆可以放宽到 15 个（四层），再多人眼看不清。"""

    items: list[int] = Field(min_length=1, max_length=15, description="待入堆的一列整数")


class GraphParams(BaseModel):
    """图论算法的输入：一张边表 + 一个起点。"""

    edges: str = Field(
        min_length=3,
        max_length=400,
        description="边表，例如 A-B:4, A-C:2, B-D:7（不带权重则视为 1）",
    )
    start: str = Field(min_length=1, max_length=8, description="起点")

    @field_validator("edges")
    @classmethod
    def check_edges(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("边表不能为空")
        return value

    @field_validator("start")
    @classmethod
    def check_start(cls, value: str) -> str:
        label = value.strip()
        if not label:
            raise ValueError("起点不能为空")
        return label
