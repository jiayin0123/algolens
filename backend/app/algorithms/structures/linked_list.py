"""反转链表——指针怎么被一根根掰回来。

为什么选它：链表的难点从来不是"存数据"，而是"指针指向哪"。
反转的过程中 prev / cur / next 三个指针同时在动，方向整个翻过来，
是把这个难点讲得最透的例子。
"""

from __future__ import annotations

from app.algorithms.nodes import LinkedListTracer


def reverse_list(items, trace: LinkedListTracer, values: list[int]):
    trace.init(f"先用 {len(values)} 个值建一条链表", n=len(values))

    first = trace.append(values[0], "创建头节点")
    trace.set_head(first, "head 指向第一个节点")
    for value in values[1:]:
        trace.append(value, f"把 {value} 接到尾部")

    trace.read(first, "从 head 出发，准备开始反转")

    prev = None
    cur = first
    trace.move("prev", None, "prev 初始为 None")
    trace.move("cur", cur, "cur 从头节点出发")

    index = 0
    while cur is not None:
        node = trace.nodes[cur]
        next_id = node.next
        trace.move("next", next_id, f"先把 {node.value} 的 next 存下来，否则改完就找不到了")
        trace.relink(cur, prev, f"把 {node.value} 的 next 掰回 prev")
        prev = cur
        trace.move("prev", prev, "prev 前进到当前节点")
        cur = next_id
        trace.move("cur", cur, "cur 前进到刚才存下的 next")
        index += 1

    trace.set_head(prev, "反转完成，head 指向原来的尾节点")
    trace.done(description=f"链表已反转，共 {index} 个节点")