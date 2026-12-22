"""链表 / 树的记录器。

这两类和数组的差别在于：状态不是"一段连续的值"，而是**一组带关系的节点**。
所以 state 里存的是 nodes + 指针，坐标由前端算（ADR-007）。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from app.algorithms.trace_core import TraceCore, TraceInvariantError
from app.schemas.step import (
    Cell,
    EventType,
    Highlight,
    HighlightKind,
    LinkedListState,
    ListNode,
    TreeNode,
    TreeState,
)


class LinkedListTracer(TraceCore):
    """单向链表：节点靠 next 串起来，只有 head 一个入口。"""

    def __init__(self, fn: Callable[..., Any], max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        self.nodes: dict[str, ListNode] = {}
        self.head: str | None = None
        self.pointers: dict[str, str] = {}
        self._counter = 0

    def _new_id(self) -> str:
        self._counter += 1
        return f"n{self._counter}"

    def _state(self) -> LinkedListState:
        return LinkedListState(
            nodes=[node.model_copy() for node in self.nodes.values()],
            head=self.head,
            pointers=dict(self.pointers),
        )

    # ── 记一步 ──────────────────────────────────────────────
    def _mark(
        self,
        event: EventType,
        line: int,
        description: str,
        highlights: list[Highlight],
        variables: dict[str, Any],
    ) -> None:
        self._emit(event, line, description, highlights, variables)

    def init(self, description: str | None = None, **variables: Any) -> None:
        self._mark(
            EventType.INIT,
            self._here(),
            description or "空链表",
            [],
            {"n": 0} | variables,
        )

    def append(self, value: Cell, description: str | None = None, **variables: Any) -> str:
        """在尾部接一个节点，返回它的 id。"""
        node_id = self._new_id()
        self.nodes[node_id] = ListNode(id=node_id, value=value)
        if self.head is None:
            self.head = node_id
        else:
            tail = self._tail()
            self.nodes[tail].next = node_id
        self._mark(
            EventType.PUSH,
            self._here(),
            description or f"新建节点 {value}，接到链表尾部",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.ACTIVE)],
            {"value": value} | variables,
        )
        return node_id

    def _tail(self) -> str:
        node_id = self.head
        assert node_id is not None
        while self.nodes[node_id].next is not None:
            node_id = self.nodes[node_id].next
        return node_id

    def read(self, node_id: str, description: str | None = None, **variables: Any) -> Cell:
        node = self.nodes[node_id]
        self._mark(
            EventType.PEEK,
            self._here(),
            description or f"读节点 {node.value}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.PIVOT)],
            {"value": node.value} | variables,
        )
        return node.value

    def relink(
        self,
        node_id: str,
        target: str | None,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """改写 node.next —— 反转链表的核心操作。"""
        if node_id not in self.nodes:
            raise TraceInvariantError(f"不存在节点 {node_id}")
        self.nodes[node_id].next = target
        target_label = "None" if target is None else str(self.nodes[target].value)
        self._mark(
            EventType.WRITE,
            self._here(),
            description or f"把 {self.nodes[node_id].value} 的 next 指向 {target_label}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.SWAP)],
            {"value": self.nodes[node_id].value} | variables,
        )

    def move(self, name: str, node_id: str | None, description: str | None = None) -> None:
        """移动一个命名指针（prev / cur / next）。"""
        if node_id is None:
            self.pointers.pop(name, None)
        else:
            self.pointers[name] = node_id
        self._mark(
            EventType.RECURSE,
            self._here(),
            description or f"指针 {name} 移到 {node_id or 'None'}",
            [],
            {},
        )

    def set_head(self, node_id: str | None, description: str | None = None) -> None:
        self.head = node_id
        self._mark(
            EventType.SELECT,
            self._here(),
            description or f"head 指向 {node_id or 'None'}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.SORTED)] if node_id else [],
            {},
        )


class TreeTracer(TraceCore):
    """二叉树：节点靠 left / right 组织。堆复用同一套，只是布局提示不同。"""

    def __init__(
        self,
        fn: Callable[..., Any],
        max_steps: int = 2000,
        layout: str = "inorder",
    ) -> None:
        super().__init__(fn, max_steps)
        self.nodes: dict[str, TreeNode] = {}
        self.root: str | None = None
        self.layout = layout
        self.array: list[Cell] | None = None
        self._counter = 0

    def _new_id(self) -> str:
        self._counter += 1
        return f"t{self._counter}"

    def _state(self) -> TreeState:
        return TreeState(
            nodes=[node.model_copy() for node in self.nodes.values()],
            root=self.root,
            layout=self.layout,  # type: ignore[arg-type]
            array=self._array_view(),
        )

    def _array_view(self) -> list[Cell] | None:
        """堆的数组视图。

        节点 id 是 t1, t2, ... 按创建顺序编号，正好等于层序 = 数组下标顺序。
        所以数组视图直接由节点推出来，**不需要算法手工同步**——
        手工同步迟早会和树不一致。
        """
        if self.layout != "level" or not self.nodes:
            return None
        ordered = sorted(self.nodes.values(), key=lambda node: int(node.id[1:]))
        return [node.value for node in ordered]

    def init(self, description: str | None = None, **variables: Any) -> None:
        self._emit(
            EventType.INIT, self._here(), description or "空树", [], {"n": 0} | variables
        )

    def add(
        self,
        parent_id: str | None,
        side: str,
        value: Cell,
        description: str | None = None,
        **variables: Any,
    ) -> str:
        """创建节点并挂到父节点上，合成**一步**。

        不拆成"先建节点、再挂上去"两件事：那样中间会有一帧
        "节点存在但不在树上"，UI 上表现为一个孤零零的方块，没有意义。
        """
        node_id = self._new_id()
        self.nodes[node_id] = TreeNode(id=node_id, value=value)

        if parent_id is None:
            self.root = node_id
            where = "根节点"
        else:
            if side == "left":
                self.nodes[parent_id].left = node_id
            else:
                self.nodes[parent_id].right = node_id
            where = (
                f"{self.nodes[parent_id].value} 的"
                f"{'左' if side == 'left' else '右'}孩子"
            )

        self._emit(
            EventType.PUSH,
            self._here(),
            description or f"把 {value} 挂到{where}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.ACTIVE)],
            {"value": value} | variables,
        )
        return node_id

    def visit(self, node_id: str, description: str | None = None, **variables: Any) -> Cell:
        node = self.nodes[node_id]
        self._emit(
            EventType.COMPARE,
            self._here(),
            description or f"访问节点 {node.value}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.PIVOT)],
            {"value": node.value} | variables,
        )
        return node.value

    def compare_with(
        self, node_id: str, target: Cell, description: str | None = None, **variables: Any
    ) -> bool:
        """返回 target 是否比当前节点大（决定往哪边走）。"""
        node = self.nodes[node_id]
        bigger = target > node.value
        direction = "右" if bigger else "左"
        self._emit(
            EventType.COMPARE,
            self._here(),
            description or f"{target} 与 {node.value} 比较，{'大' if bigger else '小'}于它，走{direction}边",
            [
                Highlight(target=f"node:{node_id}", kind=HighlightKind.COMPARE),
            ],
            {"value": node.value, "target": target} | variables,
        )
        return bigger

    def place(
        self, node_id: str, description: str | None = None, **variables: Any
    ) -> None:
        """标记某节点已完成它的使命（例如堆调整到位）。"""
        node = self.nodes[node_id]
        self._emit(
            EventType.MARK_SORTED,
            self._here(),
            description or f"{node.value} 已经到位",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.SORTED)],
            {"value": node.value} | variables,
        )

    def swap_values(
        self,
        first: str,
        second: str,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """交换两个节点的值（堆的上浮/下沉）。"""
        a, b = self.nodes[first], self.nodes[second]
        a.value, b.value = b.value, a.value
        self._emit(
            EventType.SWAP,
            self._here(),
            description or f"{b.value} 与 {a.value} 交换位置",
            [
                Highlight(target=f"node:{first}", kind=HighlightKind.SWAP),
                Highlight(target=f"node:{second}", kind=HighlightKind.SWAP),
            ],
            dict(variables),
        )


class TreeSnapshotTracer(TraceCore):
    """通用树快照记录器。

    适合自带节点对象的树（AVL、线段树、Trie、霍夫曼树）：
    节点只要提供 value，以及 left/right 或 children，就能被拍成快照。
    颜色和角标（平衡因子、区间、结束标记）从节点属性读取。
    """

    def __init__(
        self,
        fn: Callable[..., Any],
        max_steps: int = 2000,
        layout: str = "inorder",
    ) -> None:
        super().__init__(fn, max_steps)
        self.nodes: dict[str, TreeNode] = {}
        self.root: str | None = None
        self.layout = layout
        self._counter = 0

    def _id(self, node: Any) -> str | None:
        if node is None or getattr(node, "value", None) is None:
            return None
        node_id = getattr(node, "nid", None)
        if node_id is None:
            self._counter += 1
            node_id = f"t{self._counter}"
            node.nid = node_id
        return node_id

    def _state(self) -> TreeState:
        ordered = sorted(self.nodes.values(), key=lambda node: int(node.id[1:]))
        return TreeState(
            nodes=[node.model_copy() for node in ordered],
            root=self.root,
            layout=self.layout,  # type: ignore[arg-type]
            array=None,
        )

    def sync(
        self,
        root: Any,
        event: EventType,
        description: str,
        highlights: Iterable[Any] | None = None,
        kind: HighlightKind = HighlightKind.ACTIVE,
        **variables: Any,
    ) -> None:
        collected: list[TreeNode] = []

        def walk(node: Any) -> str | None:
            if node is None or getattr(node, "value", None) is None:
                return None
            node_id = self._id(node)
            left = walk(getattr(node, "left", None))
            right = walk(getattr(node, "right", None))
            raw_children = getattr(node, "children", None)
            children = (
                [walk(child) for child in raw_children] if raw_children is not None else None
            )
            collected.append(
                TreeNode(
                    id=node_id,
                    value=node.value,
                    left=left,
                    right=right,
                    children=[child for child in children if child is not None] if children is not None else None,
                    color=getattr(node, "color", None),
                    badge=getattr(node, "badge", None),
                )
            )
            return node_id

        self.root = walk(root)
        self.nodes = {node.id: node for node in collected}

        marks: list[Highlight] = []
        for item in highlights or []:
            node_id = item if isinstance(item, str) else self._id(item)
            if node_id is not None:
                marks.append(Highlight(target=f"node:{node_id}", kind=kind))

        self._emit(event, self._here(), description, marks, variables)
