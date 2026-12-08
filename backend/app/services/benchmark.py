"""复杂度与性能实验。

三个页面共享同一套底层能力：
- 真实跑算法（不是查表）
- 用**操作计数**而不是墙钟时间来衡量增长

为什么不用墙钟时间：
    同一段代码在不同机器、不同负载下的耗时能差 5 倍以上。
    如果图表的形状随机器而变，那它讲的就不是算法复杂度，而是这台电脑的性能。
    操作计数是确定的——同样的输入、同样的算法，永远得到同样的数字。

墙钟时间仍然采集，但只用来做"同一台机器上的横向对比"，并且明确标注它是参考值。
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

# 一次实验规模的上限：16 组数据点足够画出曲线，又不至于让页面等太久
MAX_POINTS = 16


@dataclass
class Measurement:
    """一个数据点：规模 n 对应多少次操作、耗时多少。"""

    n: int
    operations: int
    duration_ms: float


@dataclass
class Benchmark:
    slug: str
    label: str
    points: list[Measurement] = field(default_factory=list)
    # 实测出来的增长阶，例如 "O(n²)"
    growth: str = ""
    # 用最小二乘拟合出的指数，用来验证 growth 的判断
    exponent: float = 0.0


class OperationCounter:
    """给算法插一个计数器：每次比较/交换/访问都 +1。

    刻意做成"显式调用"而不是字节码插桩——这样算法代码里能看出计数点在哪，
    读数的人知道自己在数什么。
    """

    __slots__ = ("count",)

    def __init__(self) -> None:
        self.count = 0

    def tick(self, amount: int = 1) -> None:
        self.count += amount


# ── 被测算法 ────────────────────────────────────────────
# 这些是"实验用"的精简实现：只需要结果和操作数，不需要步骤记录。


def bubble(items: list[int], counter: OperationCounter) -> list[int]:
    a = list(items)
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            counter.tick()  # 比较一次
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                counter.tick()  # 交换一次
                swapped = True
        if not swapped:
            break
    return a


def selection(items: list[int], counter: OperationCounter) -> list[int]:
    a = list(items)
    n = len(a)
    for i in range(n - 1):
        smallest = i
        for j in range(i + 1, n):
            counter.tick()  # 比较一次
            if a[j] < a[smallest]:
                smallest = j
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            counter.tick()
    return a


def insertion(items: list[int], counter: OperationCounter) -> list[int]:
    a = list(items)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            counter.tick()  # 比较一次
            if a[j] <= key:
                break
            a[j + 1] = a[j]
            counter.tick()  # 移动一次
            j -= 1
        a[j + 1] = key
    return a


def merge(items: list[int], counter: OperationCounter) -> list[int]:
    a = list(items)

    def sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid + 1, hi)
        buffer = a[lo : hi + 1]
        counter.tick(len(buffer))  # 复制到暂存区
        i, j, k = 0, mid - lo + 1, lo
        while i <= mid - lo and j <= hi - lo:
            counter.tick()
            if buffer[i] <= buffer[j]:
                a[k] = buffer[i]
                i += 1
            else:
                a[k] = buffer[j]
                j += 1
            k += 1
        while i <= mid - lo:
            a[k] = buffer[i]
            i += 1
            k += 1
            counter.tick()
        while j <= hi - lo:
            a[k] = buffer[j]
            j += 1
            k += 1
            counter.tick()

    sort(0, len(a) - 1)
    return a


def quick(items: list[int], counter: OperationCounter) -> list[int]:
    a = list(items)

    def sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        pivot = a[hi]
        i = lo - 1
        for j in range(lo, hi):
            counter.tick()
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
                if i != j:
                    counter.tick()
        a[i + 1], a[hi] = a[hi], a[i + 1]
        if i + 1 != hi:
            counter.tick()
        sort(lo, i)
        sort(i + 2, hi)

    sort(0, len(a) - 1)
    return a


def binary_search(items: list[int], counter: OperationCounter, target: int) -> int:
    lo, hi = 0, len(items) - 1
    while lo <= hi:
        counter.tick()
        mid = (lo + hi) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


SORTERS: dict[str, tuple[str, Callable]] = {
    "bubble": ("冒泡排序", bubble),
    "selection": ("选择排序", selection),
    "insertion": ("插入排序", insertion),
    "merge": ("归并排序", merge),
    "quick": ("快速排序", quick),
}


def _inputs(n: int, shape: str) -> list[int]:
    if shape == "reversed":
        return list(range(n, 0, -1))
    if shape == "sorted":
        return list(range(1, n + 1))
    # 固定的"随机"序列：用线性同余生成器，保证每次跑出来的数据一样
    values: list[int] = []
    seed = 12345
    for _ in range(n):
        seed = (1103515245 * seed + 12345) % (2**31)
        values.append(seed % (n * 10) + 1)
    return values


def _fit_exponent(points: list[Measurement]) -> float:
    """用 log-log 斜率估增长阶：log(T) = k·log(n) + b，k 就是指数。"""
    usable = [(p.n, p.operations) for p in points if p.n > 1 and p.operations > 0]
    if len(usable) < 2:
        return 0.0

    import math

    xs = [math.log(n) for n, _ in usable]
    ys = [math.log(ops) for _, ops in usable]
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = sum((x - mean_x) ** 2 for x in xs)
    return numerator / denominator if denominator else 0.0


def _growth_label(exponent: float) -> str:
    if exponent < 1.15:
        return "≈ O(n)"
    if exponent < 1.5:
        return "≈ O(n log n)"
    if exponent < 2.3:
        return "≈ O(n²)"
    return "超过 O(n²)"


def run_benchmark(
    slug: str,
    sizes: list[int],
    shape: str = "random",
    repeats: int = 1,
) -> Benchmark:
    """跑一组规模，返回每个规模的操作数与耗时。"""
    label, fn = SORTERS[slug]
    benchmark = Benchmark(slug=slug, label=label)

    for n in sizes[:MAX_POINTS]:
        data = _inputs(n, shape)
        counter = OperationCounter()

        started = time.perf_counter()
        for _ in range(repeats):
            result = fn(data, counter)
            # 正确性自检：跑出来的结果必须是有序的，否则测的不是这个算法
            if result != sorted(data):
                raise AssertionError(f"{slug} 在 n={n} 时排序结果不正确")
        duration_ms = ((time.perf_counter() - started) * 1000) / repeats

        benchmark.points.append(
            Measurement(n=n, operations=counter.count, duration_ms=round(duration_ms, 3))
        )

    benchmark.exponent = round(_fit_exponent(benchmark.points), 2)
    benchmark.growth = _growth_label(benchmark.exponent)
    return benchmark


def compare_sorters(sizes: list[int], shape: str = "random", repeats: int = 3) -> list[Benchmark]:
    """同一组输入跑全部排序算法，用于横向对比。"""
    return [run_benchmark(slug, sizes, shape, repeats) for slug in SORTERS]


def search_growth(sizes: list[int], repeats: int = 200) -> Benchmark:
    """二分查找 vs 线性查找的操作数对比。

    返回二分查找的数据；线性查找用 n/2 的理论值叠加显示。
    """
    benchmark = Benchmark(slug="binary-search", label="二分查找")

    for n in sizes[:MAX_POINTS]:
        data = list(range(1, n + 1))
        target = data[-1]  # 故意找最后一个：线性查找最坏，二分仍然 log n
        counter = OperationCounter()

        started = time.perf_counter()
        for _ in range(repeats):
            index = binary_search(data, counter, target)
            if index != n - 1:
                raise AssertionError("二分查找结果错误")
        duration_ms = ((time.perf_counter() - started) * 1000) / repeats

        benchmark.points.append(
            Measurement(n=n, operations=counter.count // repeats, duration_ms=round(duration_ms, 4))
        )

    benchmark.exponent = round(_fit_exponent(benchmark.points), 2)
    benchmark.growth = "≈ O(log n)"
    return benchmark