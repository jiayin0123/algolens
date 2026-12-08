"""希尔排序——插入排序的"分组加强版"。

它先用大间隔做粗排，让元素一次跳很远；间隔逐步缩小，最后一轮就是普通插入排序。
因为此时数组已经"大致有序"，插入排序会非常快。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def shell_sort(items: list[int], trace: Tracer):
    n = len(items)
    gap = n // 2

    trace.init(f"{n} 个元素，初始间隔 {gap}：先隔得远一点粗排")

    while gap > 0:
        trace.focus(0, n - 1, f"间隔 {gap}：同一组里的元素相隔 {gap} 个位置")
        for i in range(gap, n):
            j = i
            while j >= gap:
                trace.compare(j - gap, j, f"间隔 {gap}：比较 a[{j - gap}] 与 a[{j}]")
                if items[j - gap] <= items[j]:
                    break
                items[j - gap], items[j] = items[j], items[j - gap]
                trace.swap(j - gap, j, f"隔了 {gap} 个位置逆序，交换")
                j -= gap
        gap //= 2
        if gap > 0:
            trace.mark(
                range(n),
                f"间隔缩到 {gap}：数组已经比上一轮更整齐了",
            )

    trace.done(marks=range(n))