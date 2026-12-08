"""选择排序——真实实现 + 步骤记录。

每一轮在未排序区间里找最小值，然后和区间首位交换。
和冒泡的差别：比较次数一样，但**交换次数从 O(n²) 降到 O(n)**，
这个差别正好能在播放器里看出来（swap 步骤明显更少）。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def selection_sort(items: list[int], trace: Tracer):
    n = len(items)
    trace.init()
    for i in range(n - 1):
        min_idx = i
        trace.select(min_idx, i=i)
        for j in range(i + 1, n):
            trace.compare(j, min_idx, i=i, j=j, min_idx=min_idx)
            if items[j] < items[min_idx]:
                min_idx = j
                trace.select(min_idx, i=i, j=j)
        if min_idx != i:
            items[i], items[min_idx] = items[min_idx], items[i]
            trace.swap(i, min_idx, i=i, min_idx=min_idx)
        trace.mark(range(i + 1), i=i, min_idx=min_idx)
    trace.done(marks=range(n))
