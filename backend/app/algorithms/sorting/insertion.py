"""插入排序——真实实现 + 步骤记录。

它和前面两个算法的关键差别：**元素不是交换，而是右移**。
一个值被抽到 key 里，比它大的元素逐个右移一格腾位置，最后把 key 放回去。
所以这里记录的是 write 事件（写入），而不是 swap。

另一个差别：比较时 key 已经不在数组里了，所以只能高亮单个位置。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def insertion_sort(items: list[int], trace: Tracer):
    n = len(items)
    trace.init()
    for i in range(1, n):
        key = items[i]
        j = i - 1
        while j >= 0:
            trace.compare_key(j, key, i=i, j=j)
            if items[j] <= key:
                break
            items[j + 1] = items[j]
            trace.shift(j, j + 1, i=i, j=j)
            j -= 1
        items[j + 1] = key
        trace.place(j + 1, key, i=i, key=key)
        trace.mark(range(i + 1), i=i)
    trace.done(marks=range(n))
