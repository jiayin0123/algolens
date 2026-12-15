"""红黑树：插入建树，再删除一个目标值。

红黑树是二叉搜索树的加强版：每个节点多带一个颜色，靠五条性质把树高
压在 O(log n)。插入和删除都可能破坏性质，靠「变色 + 旋转」修回来。

这里刻意把树的真实结构放在算法里（Node + parent 指针），记录器只负责
把它拍成快照。这样代码面板上看到的就是红黑树本身的逻辑，而不是被
记录器包装过的调用序列。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from app.algorithms.trace_core import TraceCore
from app.schemas.step import (
    EventType,
    Highlight,
    HighlightKind,
    TreeNode,
    TreeState,
)


class RedBlackTracer(TraceCore):
    """把带颜色的树拍成 TreeState。

    和 TreeTracer 的区别：节点是算法自己维护的对象（带 parent / color），
    这里只负责遍历、分配稳定的节点 id、记录每一帧。
    """

    def __init__(self, fn: Callable[..., Any], max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        self.nodes: dict[str, TreeNode] = {}
        self.root: str | None = None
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
            layout="inorder",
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
            collected.append(
                TreeNode(
                    id=node_id,
                    value=node.value,
                    left=left,
                    right=right,
                    color=getattr(node, "color", None),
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


def red_black_tree(items, trace: RedBlackTracer, values: list[int], target: int):
    """先按 values 顺序建立红黑树，再删除 target。"""

    class Node:
        __slots__ = ("value", "color", "left", "right", "parent", "nid")

        def __init__(self, value: int | None, color: str = "red"):
            self.value = value
            self.color = color
            self.left = None
            self.right = None
            self.parent = None
            self.nid = None

    nil = Node(None, "black")
    nil.left = nil.right = nil.parent = nil
    root = nil

    def rotate_left(x):
        nonlocal root
        y = x.right
        x.right = y.left
        if y.left is not nil:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is nil:
            root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def rotate_right(x):
        nonlocal root
        y = x.left
        x.left = y.right
        if y.right is not nil:
            y.right.parent = x
        y.parent = x.parent
        if x.parent is nil:
            root = y
        elif x is x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        y.right = x
        x.parent = y

    def fix_insert(z):
        while z.parent.color == "red":
            if z.parent is z.parent.parent.left:
                uncle = z.parent.parent.right
                if uncle.color == "red":
                    z.parent.color = "black"
                    uncle.color = "black"
                    z.parent.parent.color = "red"
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "叔叔是红色：父叔染黑、祖父染红，问题上移",
                        highlights=[z, z.parent, uncle],
                        kind=HighlightKind.SWAP,
                    )
                    z = z.parent.parent
                else:
                    if z is z.parent.right:
                        z = z.parent
                        rotate_left(z)
                    z.parent.color = "black"
                    z.parent.parent.color = "red"
                    rotate_right(z.parent.parent)
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "叔叔是黑色：旋转 + 重新染色，局部恢复平衡",
                        highlights=[z.parent, z.parent.parent],
                        kind=HighlightKind.SWAP,
                    )
            else:
                uncle = z.parent.parent.left
                if uncle.color == "red":
                    z.parent.color = "black"
                    uncle.color = "black"
                    z.parent.parent.color = "red"
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "叔叔是红色：父叔染黑、祖父染红，问题上移",
                        highlights=[z, z.parent, uncle],
                        kind=HighlightKind.SWAP,
                    )
                    z = z.parent.parent
                else:
                    if z is z.parent.left:
                        z = z.parent
                        rotate_right(z)
                    z.parent.color = "black"
                    z.parent.parent.color = "red"
                    rotate_left(z.parent.parent)
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "叔叔是黑色：旋转 + 重新染色，局部恢复平衡",
                        highlights=[z.parent, z.parent.parent],
                        kind=HighlightKind.SWAP,
                    )
        root.color = "black"

    def transplant(u, v):
        nonlocal root
        if u.parent is nil:
            root = v
        elif u is u.parent.left:
            u.parent.left = v
        else:
            u.parent.right = v
        v.parent = u.parent

    def minimum(x):
        while x.left is not nil:
            x = x.left
        return x

    def fix_delete(x):
        nonlocal root
        while x is not root and x.color == "black":
            if x is x.parent.left:
                brother = x.parent.right
                if brother.color == "red":
                    brother.color = "black"
                    x.parent.color = "red"
                    rotate_left(x.parent)
                    brother = x.parent.right
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟是红色，先左旋把它换成黑色",
                        highlights=[brother, x.parent],
                        kind=HighlightKind.SWAP,
                    )
                if brother.left.color == "black" and brother.right.color == "black":
                    brother.color = "red"
                    x = x.parent
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟的两个孩子都是黑色，兄弟染红并上移",
                        highlights=[brother, x],
                        kind=HighlightKind.SWAP,
                    )
                else:
                    if brother.right.color == "black":
                        brother.left.color = "black"
                        brother.color = "red"
                        rotate_right(brother)
                        brother = x.parent.right
                        trace.sync(
                            root,
                            EventType.WRITE,
                            "删除修正：兄弟右孩子是黑色，先做双旋",
                            highlights=[brother, x.parent],
                            kind=HighlightKind.SWAP,
                        )
                    brother.color = x.parent.color
                    x.parent.color = "black"
                    brother.right.color = "black"
                    rotate_left(x.parent)
                    x = root
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟右孩子是红色，旋转收尾",
                        highlights=[brother, x],
                        kind=HighlightKind.SWAP,
                    )
            else:
                brother = x.parent.left
                if brother.color == "red":
                    brother.color = "black"
                    x.parent.color = "red"
                    rotate_right(x.parent)
                    brother = x.parent.left
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟是红色，先右旋把它换成黑色",
                        highlights=[brother, x.parent],
                        kind=HighlightKind.SWAP,
                    )
                if brother.left.color == "black" and brother.right.color == "black":
                    brother.color = "red"
                    x = x.parent
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟的两个孩子都是黑色，兄弟染红并上移",
                        highlights=[brother, x],
                        kind=HighlightKind.SWAP,
                    )
                else:
                    if brother.left.color == "black":
                        brother.right.color = "black"
                        brother.color = "red"
                        rotate_left(brother)
                        brother = x.parent.left
                        trace.sync(
                            root,
                            EventType.WRITE,
                            "删除修正：兄弟左孩子是黑色，先做双旋",
                            highlights=[brother, x.parent],
                            kind=HighlightKind.SWAP,
                        )
                    brother.color = x.parent.color
                    x.parent.color = "black"
                    brother.left.color = "black"
                    rotate_right(x.parent)
                    x = root
                    trace.sync(
                        root,
                        EventType.WRITE,
                        "删除修正：兄弟左孩子是红色，旋转收尾",
                        highlights=[brother, x],
                        kind=HighlightKind.SWAP,
                    )
        x.color = "black"

    def delete_node(z):
        y = z
        y_original = y.color
        if z.left is nil:
            x = z.right
            transplant(z, z.right)
        elif z.right is nil:
            x = z.left
            transplant(z, z.left)
        else:
            y = minimum(z.right)
            y_original = y.color
            x = y.right
            if y.parent is z:
                x.parent = y
            else:
                transplant(y, y.right)
                y.right = z.right
                y.right.parent = y
            transplant(z, y)
            y.left = z.left
            y.left.parent = y
            y.color = z.color
        trace.sync(
            root,
            EventType.WRITE,
            f"删除 {z.value}：用后继替换并摘掉节点",
            highlights=[y],
            kind=HighlightKind.SWAP,
            target=z.value,
        )
        if y_original == "black":
            fix_delete(x)

    trace.sync(
        root,
        EventType.INIT,
        "空的红黑树，准备按顺序插入",
        n=len(values),
        target=target,
    )

    for value in values:
        z = Node(value)
        z.left = z.right = nil
        y = nil
        x = root
        while x is not nil:
            y = x
            if z.value < x.value:
                trace.sync(
                    root,
                    EventType.COMPARE,
                    f"插入 {value}：{value} < {x.value}，向左走",
                    highlights=[x],
                    kind=HighlightKind.COMPARE,
                    value=value,
                )
                x = x.left
            else:
                trace.sync(
                    root,
                    EventType.COMPARE,
                    f"插入 {value}：{value} > {x.value}，向右走",
                    highlights=[x],
                    kind=HighlightKind.COMPARE,
                    value=value,
                )
                x = x.right
        z.parent = y
        if y is nil:
            root = z
        elif z.value < y.value:
            y.left = z
        else:
            y.right = z
        trace.sync(
            root,
            EventType.PUSH,
            f"把 {value} 挂成红色新节点，从它开始修颜色",
            highlights=[z],
            kind=HighlightKind.ACTIVE,
            value=value,
        )
        fix_insert(z)
        trace.sync(
            root,
            EventType.WRITE,
            f"插入 {value} 完成：根保持黑色",
            highlights=[root],
            kind=HighlightKind.SORTED,
            value=value,
        )

    x = root
    while x is not nil and x.value != target:
        x = x.left if target < x.value else x.right

    if x is nil:
        trace.sync(
            root,
            EventType.WRITE,
            f"{target} 不在树中，没有可删除的节点",
            target=target,
        )
    else:
        trace.sync(
            root,
            EventType.SELECT,
            f"找到 {target}，开始删除",
            highlights=[x],
            kind=HighlightKind.PIVOT,
            target=target,
        )
        delete_node(x)

    trace.sync(
        root,
        EventType.DONE,
        f"删除 {target} 后的红黑树",
        highlights=[root] if root is not nil else [],
        kind=HighlightKind.SORTED,
        target=target,
    )
