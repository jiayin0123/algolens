"""堆排序——把"堆"这个数据结构和"排序"这件事连起来。

它同时用到两个已有的可视化能力：数组视图（原地交换）+ 堆序性质（父子下标关系）。
和归并/快排的区别在于：归并要额外空间，快排靠递归，堆排序**完全原地**且没有递归。
"""

from __future__ import annotations

from app.algorithms.base import Tracer


def heap_sort(items: list[int], trace: Tracer):
    n = len(items)

    def sift_down(root: int, end: int) -> None:
        """把 root 往下沉，直到它不小于两个孩子。"""
        while 2 * root + 1 <= end:
            child = 2 * root + 1
            target = root
            trace.compare(target, child)
            if items[target] < items[child]:
                target = child
            if child + 1 <= end:
                trace.compare(target, child + 1)
                if items[target] < items[child + 1]:
                    target = child + 1
            if target == root:
                return
            items[root], items[target] = items[target], items[root]
            trace.swap(root, target, f"父节点比孩子小，把 a[{root}] 往下沉")
            root = target

    trace.init(f"先建大顶堆（{n} 个元素），再把堆顶逐个换到末尾")

    for start in range(n // 2 - 1, -1, -1):
        trace.focus(start, n - 1, f"从下标 {start} 开始下沉，把子树调成大顶堆")
        sift_down(start, n - 1)

    trace.mark(range(n), "大顶堆建好了：每个父节点都不小于它的孩子")

    for end in range(n - 1, 0, -1):
        # 堆顶和末尾相等时交换是空操作——不记录，否则会产出一条"什么也没动"的步骤
        if items[0] != items[end]:
            items[0], items[end] = items[end], items[0]
            trace.swap(0, end, f"把堆顶最大值放到 a[{end}]")
        trace.mark(range(end, n), f"a[{end}] 就位，参与排序的元素少一个")
        trace.focus(0, end - 1, f"堆顶被换走了，重新调整前 {end} 个元素")
        sift_down(0, end - 1)

    trace.done(marks=range(n))