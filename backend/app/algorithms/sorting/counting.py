"""计数排序——不比较元素，只数每个值出现了几次。

适用前提：待排序的整数范围要小。代价是 O(最大值) 的额外空间，
换来 O(n + k) 的时间——比任何比较排序都快，因为它根本没在比较。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def counting_sort(items: list[int], trace: Tracer):
    n = len(items)
    maximum = max(items)

    trace.init(f"{n} 个元素，最大值 {maximum}：准备一个长度 {maximum + 1} 的计数数组")

    counts = [0] * (maximum + 1)

    # 1. 统计每个值出现几次
    for index, value in enumerate(items):
        counts[value] += 1
        trace.write(index, items[index], f"a[{index}] = {value}，把计数数组的 {value} 位置加一")

    trace.copied(0, maximum, counts, f"计数完成：每个值出现的次数就在下标 {0}–{maximum} 上")

    # 2. 前缀和：算出每个值最终应该落在哪个位置
    for value in range(1, maximum + 1):
        counts[value] += counts[value - 1]
    trace.copied(
        0,
        maximum,
        counts,
        "把计数改成前缀和：counts[v] 现在表示「不大于 v 的元素有几个」",
    )

    # 3. 从后往前放，保证稳定
    result = [0] * n
    for index in range(n - 1, -1, -1):
        value = items[index]
        counts[value] -= 1
        result[counts[value]] = value

    # 4. 写回原数组（每一步都要经过追踪器，否则状态会跳变）
    for index in range(n):
        items[index] = result[index]
        trace.write(index, result[index], f"把排好的 {result[index]} 写到 a[{index}]")

    trace.done(marks=range(n))