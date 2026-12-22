"""贪心：活动选择与霍夫曼编码。"""

from __future__ import annotations

import heapq

from app.algorithms.expanded.params import parse_intervals
from app.algorithms.matrix import MatrixTracer
from app.algorithms.nodes import TreeSnapshotTracer
from app.schemas.step import EventType, HighlightKind


def activity_selection(items, trace: MatrixTracer, text: str):
    intervals = parse_intervals(text)
    ordered = sorted(intervals, key=lambda interval: (interval[1], interval[0]))
    rows = [[start, end, ""] for start, end in ordered]
    labels = [f"活动{i + 1}" for i in range(len(ordered))]

    trace.sync(
        rows,
        EventType.INIT,
        f"先按结束时间排序：{ordered}",
        row_labels=labels,
        col_labels=["开始", "结束", "选择"],
    )

    last_end = -1
    selected = 0
    for index, (start, end) in enumerate(ordered):
        if start >= last_end:
            rows[index][2] = "选"
            selected += 1
            last_end = end
            trace.sync(
                rows,
                EventType.WRITE,
                f"活动 {index + 1}（{start}-{end}）不冲突，选它；当前结束时间 {last_end}",
                highlights=[(index, 0), (index, 1), (index, 2)],
            )
        else:
            rows[index][2] = "跳"
            trace.sync(
                rows,
                EventType.COMPARE,
                f"活动 {index + 1}（{start}-{end}）和已选区间重叠，跳过",
                highlights=[(index, 0), (index, 1)],
                kind=HighlightKind.COMPARE,
            )

    trace.sync(
        rows,
        EventType.DONE,
        f"一共选了 {selected} 个活动",
        kind=HighlightKind.SORTED,
        value=selected,
    )


def huffman(items, trace: TreeSnapshotTracer):
    class Node:
        __slots__ = ("value", "left", "right", "children", "badge", "nid")

        def __init__(self, value: int, badge: str = ""):
            self.value = value
            self.left = None
            self.right = None
            self.children = None
            self.badge = badge
            self.nid = None

    frequencies = list(items)
    heap: list[tuple[int, int, Node]] = []
    for index, frequency in enumerate(frequencies):
        heapq.heappush(heap, (frequency, index, Node(frequency, chr(65 + index))))
    counter = len(frequencies)

    def forest_root() -> Node:
        root = Node(sum(frequency for frequency in frequencies), "森林")
        root.children = [node for _, _, node in sorted(heap, key=lambda item: (item[0], item[1]))]
        return root

    trace.sync(
        forest_root(),
        EventType.INIT,
        f"先把 {len(frequencies)} 个频率放进最小堆",
    )

    while len(heap) > 1:
        left_freq, _, left_node = heapq.heappop(heap)
        right_freq, _, right_node = heapq.heappop(heap)
        parent = Node(left_freq + right_freq)
        parent.left = left_node
        parent.right = right_node
        heapq.heappush(heap, (parent.value, counter, parent))
        counter += 1
        trace.sync(
            forest_root(),
            EventType.WRITE,
            f"合并 {left_freq} 和 {right_freq}，得到 {parent.value}",
            highlights=[left_node, right_node, parent],
        )

    root = heap[0][2]

    def assign(node: Node, code: str) -> None:
        if node.left is None and node.right is None:
            node.badge = f"{node.badge}:{code}"
            return
        assign(node.left, code + "0")
        assign(node.right, code + "1")

    assign(root, "")
    trace.sync(
        root,
        EventType.DONE,
        "霍夫曼树建成，叶子角标里是编码",
        kind=HighlightKind.SORTED,
    )
