"""线性查找——最朴素的查找，但它是"上界"的意义所在。

二分查找是 O(log n)，但前提是数组有序。如果数据本来无序、又只查一次，
那么排序的成本 O(n log n) 反而比线性扫描 O(n) 更贵。

把它和二分放在一起看，才能理解"算法选择取决于前提"这件事。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def linear_search(items: list[int], trace: Tracer, target: int):
    trace.init(f"从第一个元素开始逐个比较，找 {target}")

    for index in range(len(items)):
        trace.probe(index, target, f"a[{index}] = {items[index]}，和目标 {target} 比较")
        if items[index] == target:
            trace.found(index, target)
            return

    trace.missed(target, f"扫完了 {len(items)} 个元素，没有 {target}")