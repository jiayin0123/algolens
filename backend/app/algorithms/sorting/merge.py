"""归并排序——真实实现 + 步骤记录。

它是唯一需要**辅助数组**的算法，也是协议第一次表达"两份数据同时存在"：
- `buffer` 是暂存区，前端多画一行；
- 比较发生在辅助数组的两端（两个有序段各自的队首），所以高亮目标是 `aux[i]`；
- 写回主数组时用 `write`，和插入排序的"右移"区分开。

稳定：合并时用 `buffer[i] <= buffer[j]` 优先取左段，相等元素不会交换顺序。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def merge_sort(items: list[int], trace: Tracer):
    buffer = [0] * len(items)

    def merge(lo, mid, hi):
        for k in range(lo, hi + 1):
            buffer[k] = items[k]
        trace.copied(lo, hi, buffer, lo=lo, hi=hi)
        i = lo
        j = mid + 1
        k = lo
        while i <= mid and j <= hi:
            trace.compare_aux(i, j, lo=lo, hi=hi)
            if buffer[i] <= buffer[j]:
                items[k] = buffer[i]
                i += 1
            else:
                items[k] = buffer[j]
                j += 1
            trace.write(k, items[k], lo=lo, hi=hi)
            k += 1
        while i <= mid:
            items[k] = buffer[i]
            trace.write(k, items[k], lo=lo, hi=hi)
            i += 1
            k += 1
        while j <= hi:
            items[k] = buffer[j]
            trace.write(k, items[k], lo=lo, hi=hi)
            j += 1
            k += 1

    def sort(lo, hi):
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        trace.focus(lo, hi, lo=lo, hi=hi)
        sort(lo, mid)
        sort(mid + 1, hi)
        merge(lo, mid, hi)

    trace.init()
    sort(0, len(items) - 1)
    trace.done(marks=range(len(items)))
