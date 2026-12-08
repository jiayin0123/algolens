"""快速排序——真实实现 + 步骤记录。

和其它三个算法不同，它是**递归**的：
- `trace.focus(lo, hi)` 进入一个子区间，之后每一步都带着这段区间（前端画成一条底纹带）；
- 基准取区间最后一个元素，分区完成后基准落在最终位置，左右两侧各自递归。

注意两个"自交换"的坑：Lomuto 分区里 i 可能等于 j，基准也可能本来就在原位。
空交换会被 `Tracer.swap` 的自检判为"没有真的交换"，所以两处都加了判断。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def quick_sort(items: list[int], trace: Tracer):
    def partition(lo, hi):
        pivot = items[hi]
        trace.pivot(hi, lo=lo, hi=hi)
        i = lo - 1
        for j in range(lo, hi):
            trace.compare(j, hi, i=i, j=j)
            if items[j] <= pivot:
                i += 1
                items[i], items[j] = items[j], items[i]
                if i != j:
                    trace.swap(i, j, i=i, j=j)
        items[i + 1], items[hi] = items[hi], items[i + 1]
        if i + 1 != hi:
            trace.swap(i + 1, hi, i=i + 1, hi=hi)
        return i + 1

    def sort(lo, hi):
        if lo >= hi:
            return
        trace.focus(lo, hi, lo=lo, hi=hi)
        p = partition(lo, hi)
        trace.mark([p], p=p)
        sort(lo, p - 1)
        sort(p + 1, hi)

    trace.init()
    sort(0, len(items) - 1)
    trace.done(marks=range(len(items)))
