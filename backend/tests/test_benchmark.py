"""复杂度实验的正确性。

这些测试守护的是"图表说的是真话"：
- 曲线上的每个点必须是真实跑出来的
- 拟合出的增长阶必须和教科书一致
- 边界参数必须被拒绝，而不是悄悄返回错误数据
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.benchmark import (
    OperationCounter,
    SORTERS,
    _fit_exponent,
    _inputs,
    bubble,
    quick,
    run_benchmark,
)

client = TestClient(app)


# ── 算法本身要正确 ──────────────────────────────────────
@pytest.mark.parametrize("slug", list(SORTERS))
def test_every_sorter_produces_sorted_output(slug):
    _, fn = SORTERS[slug]
    for shape in ("random", "sorted", "reversed"):
        data = _inputs(64, shape)
        assert fn(data, OperationCounter()) == sorted(data)


def test_operation_counter_actually_counts():
    counter = OperationCounter()
    bubble(_inputs(32, "reversed"), counter)
    assert counter.count > 0, "计数器必须被真的调用"


# ── 增长阶要能被识别出来 ────────────────────────────────
def test_bubble_is_quadratic():
    benchmark = run_benchmark("bubble", [100, 200, 400, 800])
    assert benchmark.growth == "≈ O(n²)"
    assert 1.9 <= benchmark.exponent <= 2.1


def test_merge_is_linearithmic():
    benchmark = run_benchmark("merge", [200, 400, 800, 1600])
    assert benchmark.growth == "≈ O(n log n)"
    assert 1.0 <= benchmark.exponent <= 1.35


def test_merge_beats_bubble_at_large_n():
    """n log n 和 n² 的差距必须体现在操作数上，否则图就没意义了。"""
    n = 800
    bubble_ops = run_benchmark("bubble", [n]).points[0].operations
    merge_ops = run_benchmark("merge", [n]).points[0].operations
    assert merge_ops < bubble_ops / 3, f"归并 {merge_ops} 次 vs 冒泡 {bubble_ops} 次"


def test_selection_ignores_input_shape():
    """选择排序的比较次数与输入无关——这正是它"最好情况也是 n²"的原因。

    操作数会有微小差异，但那全来自交换次数（已排序时一次都不换）。
    比较次数本身恒为 n(n-1)/2。
    """
    n = 400
    counts = {
        shape: run_benchmark("selection", [n], shape=shape).points[0].operations
        for shape in ("sorted", "reversed")
    }
    expected_comparisons = n * (n - 1) // 2

    # 差的量级只能是交换次数，最多 n 次
    assert abs(counts["sorted"] - counts["reversed"]) <= n
    # 两者都以比较次数为主体
    assert counts["sorted"] >= expected_comparisons
    assert counts["sorted"] < expected_comparisons + n


def test_insertion_is_fast_on_sorted_input():
    """插入排序在已排序输入上退化成 O(n)。"""
    sorted_bench = run_benchmark("insertion", [800], shape="sorted")
    reversed_bench = run_benchmark("insertion", [800], shape="reversed")
    assert sorted_bench.points[0].operations < reversed_bench.points[0].operations / 10


def test_fit_exponent_on_known_curve():
    """手造一条 n² 的曲线，斜率必须是 2。"""
    from app.services.benchmark import Measurement

    points = [Measurement(n=n, operations=n * n, duration_ms=0) for n in (10, 20, 40, 80)]
    assert abs(_fit_exponent(points) - 2.0) < 0.01

    linear = [Measurement(n=n, operations=n, duration_ms=0) for n in (10, 20, 40, 80)]
    assert abs(_fit_exponent(linear) - 1.0) < 0.01


# ── API ────────────────────────────────────────────────
def test_sorting_endpoint_returns_points():
    response = client.get("/api/v1/benchmark/sorting", params={"slug": "bubble", "sizes": "20,40"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["slug"] == "bubble"
    assert len(payload["points"]) == 2
    assert all(point["operations"] > 0 for point in payload["points"])


def test_sorting_endpoint_rejects_unknown_algorithm():
    response = client.get("/api/v1/benchmark/sorting", params={"slug": "nope"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_sorting_endpoint_rejects_huge_n():
    response = client.get("/api/v1/benchmark/sorting", params={"slug": "bubble", "sizes": "5000"})
    assert response.status_code == 400
    assert "2000" in response.json()["error"]["message"]


def test_sorting_endpoint_rejects_bad_shape():
    response = client.get(
        "/api/v1/benchmark/sorting", params={"slug": "bubble", "sizes": "10", "shape": "zigzag"}
    )
    assert response.status_code == 400


def test_sizes_are_sorted_and_deduplicated():
    response = client.get(
        "/api/v1/benchmark/sorting", params={"slug": "bubble", "sizes": "80,20,80,40"}
    )
    ns = [point["n"] for point in response.json()["points"]]
    assert ns == [20, 40, 80]


def test_search_endpoint_shows_the_log_gap():
    response = client.get("/api/v1/benchmark/search", params={"sizes": "16,1024,65536"})
    assert response.status_code == 200
    points = response.json()["points"]

    largest = points[-1]
    # 6.5 万个元素，二分只要十几次比较，线性要 6.5 万次
    assert largest["operations"] < 25
    assert largest["linearOperations"] == 65536


def test_search_endpoint_allows_large_n():
    """查找的规模上限比排序大得多（log n 增长慢）。"""
    response = client.get("/api/v1/benchmark/search", params={"sizes": "1000000"})
    assert response.status_code == 200
    assert response.json()["points"][0]["operations"] <= 25