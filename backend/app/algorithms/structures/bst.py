"""二叉搜索树：插入一串值，看每个新值怎么"走"到自己的位置。

核心是那句"左小右大"——每比较一次就排除一整棵子树，
所以树的形状完全由插入顺序决定。
"""

from __future__ import annotations

from app.algorithms.nodes import TreeTracer


def bst_insert(items, trace: TreeTracer, values: list[int]):
    trace.init(f"依次插入 {len(values)} 个值，看树怎么长起来", n=len(values))

    trace.add(None, "left", values[0], f"{values[0]} 成为根节点")

    for value in values[1:]:
        current = trace.root
        assert current is not None
        while True:
            bigger = trace.compare_with(current, value)
            child = trace.nodes[current].right if bigger else trace.nodes[current].left
            if child is None:
                trace.add(
                    current,
                    "right" if bigger else "left",
                    value,
                    f"{value} 比 {trace.nodes[current].value} "
                    f"{'大' if bigger else '小'}，正好挂在这一侧",
                )
                break
            current = child

    trace.done(description=f"{len(values)} 个值全部插入完成")