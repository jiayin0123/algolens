"""第二批数据结构：哈希表、AVL、Trie、线段树、树状数组、并查集。"""

from __future__ import annotations

from app.algorithms.expanded.params import parse_unions, parse_words
from app.algorithms.matrix import MatrixTracer
from app.algorithms.nodes import TreeSnapshotTracer
from app.schemas.step import EventType, HighlightKind


def hash_table(items, trace: MatrixTracer):
    keys = list(items)
    size = max(7, min(11, len(keys) + 1))
    columns = max(3, len(keys) // size + 3)
    rows = [["" for _ in range(columns)] for _ in range(size)]
    labels = [f"桶 {index}" for index in range(size)]
    col_labels = [f"链 {index + 1}" for index in range(columns)]

    trace.sync(
        rows,
        EventType.INIT,
        f"哈希表大小 {size}，用拉链法处理冲突",
        row_labels=labels,
        col_labels=col_labels,
    )

    for key in keys:
        bucket = key % size
        slot = next(
            (index for index, value in enumerate(rows[bucket]) if value == ""),
            None,
        )
        if slot is None:
            continue
        rows[bucket][slot] = key
        trace.sync(
            rows,
            EventType.PUSH,
            f"{key} 落到桶 {bucket}（{key} % {size}）",
            highlights=[(bucket, slot)],
        )

    trace.sync(rows, EventType.DONE, f"{len(keys)} 个键全部插入", kind=HighlightKind.SORTED)


def avl_tree(items, trace: TreeSnapshotTracer):
    class Node:
        __slots__ = ("value", "left", "right", "height", "badge", "nid")

        def __init__(self, value: int):
            self.value = value
            self.left = None
            self.right = None
            self.height = 1
            self.badge = "0"
            self.nid = None

    def height(node: Node | None) -> int:
        return node.height if node else 0

    def refresh(node: Node) -> Node:
        node.height = 1 + max(height(node.left), height(node.right))
        balance = height(node.left) - height(node.right)
        node.badge = f"{balance:+d}" if balance else "0"
        return node

    def rotate_right(y: Node) -> Node:
        x = y.left
        y.left = x.right
        x.right = y
        refresh(y)
        return refresh(x)

    def rotate_left(x: Node) -> Node:
        y = x.right
        x.right = y.left
        y.left = x
        refresh(x)
        return refresh(y)

    def insert(node: Node | None, value: int) -> Node:
        if node is None:
            return Node(value)
        if value < node.value:
            node.left = insert(node.left, value)
        else:
            node.right = insert(node.right, value)
        node = refresh(node)
        balance = height(node.left) - height(node.right)
        if balance > 1 and value < node.left.value:
            return rotate_right(node)
        if balance > 1 and value > node.left.value:
            node.left = rotate_left(node.left)
            return rotate_right(node)
        if balance < -1 and value > node.right.value:
            return rotate_left(node)
        if balance < -1 and value < node.right.value:
            node.right = rotate_right(node.right)
            return rotate_left(node)
        return node

    root: Node | None = None
    trace.sync(None, EventType.INIT, "空 AVL 树；节点右上角的数字是平衡因子")

    for value in items:
        root = insert(root, value)
        trace.sync(
            root,
            EventType.WRITE,
            f"插入 {value} 后重新平衡，所有节点的平衡因子已更新",
        )

    trace.sync(root, EventType.DONE, "AVL 树构建完成", kind=HighlightKind.SORTED)


def trie(items, trace: TreeSnapshotTracer, text: str):
    words = parse_words(text)

    class Node:
        __slots__ = ("value", "children", "badge", "nid")

        def __init__(self, value: str):
            self.value = value
            self.children: list[Node] = []
            self.badge = ""
            self.nid = None

    root = Node("·")
    trace.sync(root, EventType.INIT, f"空字典树，准备插入 {words}")

    for word in words:
        node = root
        for char in word:
            child = next((item for item in node.children if item.value == char), None)
            if child is None:
                child = Node(char)
                node.children.append(child)
            node = child
        node.badge = "终"
        trace.sync(root, EventType.PUSH, f"插入 {word}，路径终点标记为单词", highlights=[node])

    trace.sync(root, EventType.DONE, f"{len(words)} 个单词全部插入", kind=HighlightKind.SORTED)


def segment_tree(items, trace: TreeSnapshotTracer):
    values = list(items)
    n = len(values)

    class Node:
        __slots__ = ("value", "left", "right", "badge", "nid")

        def __init__(self, value: int, badge: str):
            self.value = value
            self.left = None
            self.right = None
            self.badge = badge
            self.nid = None

    def build(left: int, right: int) -> Node:
        if left == right:
            return Node(values[left], f"[{left},{right}]")
        mid = (left + right) // 2
        node = Node(0, f"[{left},{right}]")
        node.left = build(left, mid)
        node.right = build(mid + 1, right)
        node.value = node.left.value + node.right.value
        return node

    root = build(0, n - 1)
    trace.sync(root, EventType.INIT, "线段树建好了：每个节点存一个区间的和", kind=HighlightKind.SORTED)

    def query(node: Node, left: int, right: int, ql: int, qr: int) -> int:
        trace.sync(
            root,
            EventType.COMPARE,
            f"查询 [{ql},{qr}]：访问区间 [{left},{right}]",
            highlights=[node],
            kind=HighlightKind.COMPARE,
        )
        if ql <= left and right <= qr:
            return node.value
        mid = (left + right) // 2
        total = 0
        if ql <= mid:
            total += query(node.left, left, mid, ql, qr)
        if qr > mid:
            total += query(node.right, mid + 1, right, ql, qr)
        return total

    ql = 1 if n >= 3 else 0
    qr = n - 2 if n >= 3 else n - 1
    total = query(root, 0, n - 1, ql, qr)

    def update(node: Node, left: int, right: int, index: int, delta: int) -> None:
        node.value += delta
        if left != right:
            mid = (left + right) // 2
            if index <= mid:
                update(node.left, left, mid, index, delta)
            else:
                update(node.right, mid + 1, right, index, delta)
        trace.sync(
            root,
            EventType.WRITE,
            f"把 a[{index}] 加 {delta}，区间 [{left},{right}] 的和变成 {node.value}",
            highlights=[node],
        )

    update(root, 0, n - 1, 0, 1)
    trace.sync(
        root,
        EventType.DONE,
        f"区间 [{ql},{qr}] 的和是 {total}；单点更新后根节点变成 {root.value}",
        kind=HighlightKind.SORTED,
    )


def fenwick(items, trace: MatrixTracer):
    values = list(items)
    n = len(values)
    bit = [0] * (n + 1)
    rows = [[""] + values, bit]
    labels = ["原数组（1 起）", "树状数组"]
    col_labels = [str(index) for index in range(n + 1)]

    trace.sync(
        rows,
        EventType.INIT,
        "树状数组：bit[i] 存从 i 往前 lowbit(i) 个元素的和",
        row_labels=labels,
        col_labels=col_labels,
    )

    for index, value in enumerate(values, start=1):
        cursor = index
        while cursor <= n:
            bit[cursor] += value
            trace.sync(
                rows,
                EventType.WRITE,
                f"把 a[{index}]={value} 加入 bit[{cursor}]，当前 bit[{cursor}]={bit[cursor]}",
                highlights=[(1, cursor)],
            )
            cursor += cursor & -cursor

    cursor = n
    total = 0
    while cursor > 0:
        total += bit[cursor]
        trace.sync(
            rows,
            EventType.COMPARE,
            f"前缀查询：累加 bit[{cursor}]={bit[cursor]}，当前 {total}",
            highlights=[(1, cursor)],
            kind=HighlightKind.COMPARE,
        )
        cursor -= cursor & -cursor

    cursor = 1
    while cursor <= n:
        bit[cursor] += 1
        trace.sync(
            rows,
            EventType.WRITE,
            f"单点更新：a[1] 加 1，bit[{cursor}] 变成 {bit[cursor]}",
            highlights=[(1, cursor)],
        )
        cursor += cursor & -cursor

    trace.sync(
        rows,
        EventType.DONE,
        f"前缀和是 {total}；单点更新后 bit 已更新",
        kind=HighlightKind.SORTED,
        value=total,
    )


def union_find(items, trace: MatrixTracer, text: str):
    pairs = parse_unions(text)
    n = max(max(left, right) for left, right in pairs)
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    labels = [str(index) for index in range(1, n + 1)]

    def table() -> list[list[int]]:
        return [[parent[index], size[index]] for index in range(1, n + 1)]

    trace.sync(
        table(),
        EventType.INIT,
        f"{n} 个元素，初始各自是一个集合",
        row_labels=labels,
        col_labels=["父节点", "大小"],
    )

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            trace.sync(
                table(),
                EventType.COMPARE,
                f"查找 {x}：路径压缩，父节点指向 {parent[x]}",
                highlights=[(x - 1, 0)],
                kind=HighlightKind.COMPARE,
            )
            x = parent[x]
        return x

    for left, right in pairs:
        root_left, root_right = find(left), find(right)
        if root_left == root_right:
            trace.sync(
                table(),
                EventType.MARK_SORTED,
                f"{left} 和 {right} 已经在同一集合",
                kind=HighlightKind.MUTED,
            )
            continue
        if size[root_left] < size[root_right]:
            root_left, root_right = root_right, root_left
        parent[root_right] = root_left
        size[root_left] += size[root_right]
        trace.sync(
            table(),
            EventType.WRITE,
            f"合并：{root_right} 的根挂到 {root_left}，新大小 {size[root_left]}",
            highlights=[(root_right - 1, 0), (root_left - 1, 1)],
        )

    trace.sync(table(), EventType.DONE, "所有合并完成", kind=HighlightKind.SORTED)
