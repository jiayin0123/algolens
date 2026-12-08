"""大顶堆：逐个插入并上浮。

堆真正的洞见是"树和数组是同一份数据"——下标 i 的左孩子是 2i+1、右孩子是 2i+2。
所以这里同时呈现树和数组两种视图，边插边对着看。

数组视图由记录器自动从节点推导，算法不用手工维护两份数据。
"""

from __future__ import annotations

from app.algorithms.nodes import TreeTracer


def heap_insert(items, trace: TreeTracer, values: list[int]):
    trace.init(f"依次插入 {len(values)} 个值，每次插入后上浮到正确位置", n=len(values))

    # ids[i] 是数组下标 i 对应的节点
    ids: list[str] = []

    for value in values:
        index = len(ids)

        if index == 0:
            node_id = trace.add(None, "left", value, f"{value} 成为堆顶")
        else:
            parent = (index - 1) // 2
            node_id = trace.add(
                ids[parent],
                "left" if index % 2 == 1 else "right",
                value,
                f"{value} 插到第 {index} 位，父节点是 {trace.nodes[ids[parent]].value}",
            )
        ids.append(node_id)

        # 上浮：比自己父亲大就换
        current = index
        while current > 0:
            parent = (current - 1) // 2
            parent_node = ids[parent]
            current_node = ids[current]
            if trace.nodes[current_node].value <= trace.nodes[parent_node].value:
                trace.place(
                    current_node,
                    f"{trace.nodes[current_node].value} 不大于父节点，停在这里",
                )
                break
            trace.swap_values(
                current_node,
                parent_node,
                f"{trace.nodes[current_node].value} 比父节点大，与它交换",
            )
            current = parent

        if current == 0:
            trace.place(ids[0], f"{trace.nodes[ids[0]].value} 已经浮到堆顶")

    trace.done(description=f"{len(values)} 个值全部入堆，堆顶是最大值")