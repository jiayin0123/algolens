from __future__ import annotations

from fastapi import APIRouter, Query

from app.core.errors import ApiError
from app.services.benchmark import run_benchmark, search_growth

router = APIRouter()

# 排序的规模上限：2000 时冒泡要跑几百万次操作，再大页面会卡住
MAX_N = 2000
# 查找的规模可以大得多：log n 增长极慢，26 万也只要 18 次比较
MAX_SEARCH_N = 1_000_000
MAX_SHAPES = {"random", "sorted", "reversed"}


def _sizes(raw: str, limit: int = MAX_N) -> list[int]:
    """把 "10,20,40" 解析成规模列表，并做边界校验。"""
    try:
        values = [int(part) for part in raw.split(",") if part.strip()]
    except ValueError as exc:
        raise ApiError(
            "规模必须是整数列表，例如 10,20,40",
            field="sizes",
            hint="用逗号分隔",
        ) from exc

    if not values:
        raise ApiError("至少给一个规模", field="sizes")

    for value in values:
        if value < 2 or value > limit:
            raise ApiError(
                f"规模必须在 2–{limit} 之间，收到 {value}",
                field="sizes",
                hint=f"单次实验最多 {limit} 个元素",
            )
    return sorted(set(values))


@router.get("/benchmark/sorting", tags=["analysis"])
def sorting_benchmark(
    slug: str = Query(default="bubble", description="算法标识"),
    sizes: str = Query(default="20,40,80,160,320,640,1280"),
    shape: str = Query(default="random", description="输入形状：random / sorted / reversed"),
):
    """跑一次排序性能实验，返回每个规模的操作数与耗时。"""
    from app.services.benchmark import SORTERS

    if slug not in SORTERS:
        raise ApiError(
            f"没有这个排序算法：{slug}",
            field="slug",
            hint=f"可用：{'、'.join(SORTERS)}",
        )
    if shape not in MAX_SHAPES:
        raise ApiError(
            f"不支持的输入形状：{shape}",
            field="shape",
            hint=f"可用：{'、'.join(sorted(MAX_SHAPES))}",
        )

    benchmark = run_benchmark(slug, _sizes(sizes), shape=shape)
    return {
        "slug": benchmark.slug,
        "label": benchmark.label,
        "shape": shape,
        "growth": benchmark.growth,
        "exponent": benchmark.exponent,
        "points": [
            {"n": p.n, "operations": p.operations, "durationMs": p.duration_ms}
            for p in benchmark.points
        ],
    }


@router.get("/benchmark/search", tags=["analysis"])
def search_benchmark(
    sizes: str = Query(default="16,64,256,1024,4096,16384,65536,262144"),
):
    """二分查找 vs 线性查找：同一组规模下各要比较多少次。"""
    benchmark = search_growth(_sizes(sizes, MAX_SEARCH_N))
    return {
        "slug": "binary-search",
        "label": "二分查找",
        "growth": benchmark.growth,
        "exponent": benchmark.exponent,
        "points": [
            {
                "n": p.n,
                "operations": p.operations,
                # 线性查找的期望次数是 (n+1)/2，这里取最坏情况 n
                "linearOperations": p.n,
                "durationMs": p.duration_ms,
            }
            for p in benchmark.points
        ],
    }