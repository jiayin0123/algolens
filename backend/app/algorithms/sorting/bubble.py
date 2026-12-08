"""冒泡排序——真实实现 + 步骤记录。

`trace.*` 是执行记录器：它出现在哪一行，前端就把"当前行"高亮在哪一行。
每个调用独占一行，并且紧贴它记录的语句——这是行号唯一来源的物理保证。
变量面板只显示算法自己传进去的量（i、j、swapped），追踪器不臆造变量。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def bubble_sort(items: list[int], trace: Tracer):
    n = len(items)
    trace.init()
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            trace.compare(j, j + 1, i=i, j=j)
            if items[j] > items[j+1]:
                items[j], items[j+1] = items[j+1], items[j]
                trace.swap(j, j + 1, i=i, j=j)
                swapped = True
        trace.mark(range(n - 1 - i, n), i=i, swapped=swapped)
        if not swapped:
            break
    trace.done(marks=range(n))
