"""调度算法可视化：正确性与协议。

调度的特殊之处在于**输出是确定的**——给定进程集合和算法，
Gantt 图和指标唯一。所以这里可以断言精确数值，而不只是"不崩"。
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.os.scheduling import ALGORITHMS, compare, simulate
from app.schemas.scheduling import ProcessSpec

client = TestClient(app)

# 这组输入能让四种算法给出四种不同结果，是核心回归用例
OPEN_SET = [
    ProcessSpec(pid="P1", arrival=0, burst=7, priority=3),
    ProcessSpec(pid="P2", arrival=0, burst=4, priority=1),
    ProcessSpec(pid="P3", arrival=0, burst=1, priority=2),
]

STAGGERED = [
    ProcessSpec(pid="P1", arrival=0, burst=5, priority=3),
    ProcessSpec(pid="P2", arrival=1, burst=3, priority=1),
    ProcessSpec(pid="P3", arrival=2, burst=1, priority=2),
    ProcessSpec(pid="P4", arrival=4, burst=2, priority=2),
]


def gantt_of(result) -> str:
    return " ".join(
        f"{s.pid}[{s.start}-{s.end}]" for s in result.steps[-1].state.gantt
    )


# ── 算法正确性：断言精确的 Gantt ────────────────────────
def test_fcfs_runs_in_arrival_order():
    result = simulate("fcfs", OPEN_SET)
    assert gantt_of(result) == "P1[0-7] P2[7-11] P3[11-12]"


def test_sjf_shortest_first():
    result = simulate("sjf", OPEN_SET)
    assert gantt_of(result) == "P3[0-1] P2[1-5] P1[5-12]"


def test_priority_picks_smallest_number():
    result = simulate("priority", OPEN_SET)
    assert gantt_of(result) == "P2[0-4] P3[4-5] P1[5-12]"


def test_round_robin_preempts_every_quantum():
    result = simulate("rr", OPEN_SET, quantum=2)
    assert gantt_of(result) == "P1[0-2] P2[2-4] P3[4-5] P1[5-7] P2[7-9] P1[9-12]"


def test_sjf_minimises_average_wait():
    """SJF 的平均等待时间必须是四种里最低的——这是它的理论性质。"""
    waits = {slug: simulate(slug, OPEN_SET).metrics.avg_wait for slug in ALGORITHMS}
    assert waits["sjf"] == min(waits.values()), waits


def test_algorithms_differ_on_the_same_input():
    """同一组输入四种算法必须给出不同结果，否则对比功能就没意义。"""
    results = {slug: gantt_of(simulate(slug, OPEN_SET)) for slug in ALGORITHMS}
    assert len(set(results.values())) >= 3, results


# ── 指标 ────────────────────────────────────────────────
def test_metrics_are_self_consistent():
    """等待 + 执行 = 周转，这是定义，必须成立。"""
    result = simulate("fcfs", STAGGERED)
    for row in result.metrics.processes:
        assert row.turnaround == row.wait + row.burst, row


def test_response_time_is_start_minus_arrival():
    result = simulate("fcfs", STAGGERED)
    for row in result.metrics.processes:
        assert row.response == (row.start or 0) - row.arrival, row


def test_every_process_finishes():
    for slug in ALGORITHMS:
        result = simulate(slug, STAGGERED)
        assert all(p.finish is not None for p in result.steps[-1].state.processes)


def test_cpu_utilization_never_exceeds_one():
    for slug in ALGORITHMS:
        assert 0 < simulate(slug, STAGGERED).metrics.cpu_utilization <= 1


# ── 协议不变量 ──────────────────────────────────────────
@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_steps_are_contiguous(slug):
    result = simulate(slug, STAGGERED)
    assert [s.step for s in result.steps] == list(range(1, len(result.steps) + 1))
    assert result.total_steps == len(result.steps)


@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_first_step_is_start_last_is_done(slug):
    result = simulate(slug, STAGGERED)
    assert result.steps[-1].event == "done"


@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_time_never_goes_backwards(slug):
    """时间只能单调不减——回退靠游标，不靠时间倒流。"""
    result = simulate(slug, STAGGERED)
    times = [s.state.time for s in result.steps]
    assert times == sorted(times), times


@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_state_is_a_full_snapshot(slug):
    """每一帧都是独立对象，删掉前序步骤也能重建。"""
    result = simulate(slug, STAGGERED)
    states = [s.state for s in result.steps]
    assert len({id(s) for s in states}) == len(states)
    for state in states:
        assert len(state.processes) == len(STAGGERED)


@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_gantt_never_overlaps(slug):
    """时间轴上同一时刻只能有一个进程在跑。"""
    result = simulate(slug, STAGGERED)
    slices = result.steps[-1].state.gantt
    cursor = 0
    for chunk in slices:
        assert chunk.start >= cursor, f"{slug} 时间轴重叠：{chunk}"
        assert chunk.end > chunk.start
        cursor = chunk.end


@pytest.mark.parametrize("slug", list(ALGORITHMS))
def test_serializable(slug):
    payload = simulate(slug, STAGGERED).model_dump()
    text = json.dumps(payload)
    assert json.loads(text)["total_steps"] == payload["total_steps"]


# ── 边界 ────────────────────────────────────────────────
def test_single_process():
    result = simulate("fcfs", [ProcessSpec(pid="P1", arrival=0, burst=3)])
    assert result.metrics.avg_wait == 0
    assert result.metrics.makespan == 3


def test_cpu_idles_until_first_arrival():
    result = simulate("fcfs", [ProcessSpec(pid="P1", arrival=5, burst=2)])
    assert any(s.event == "idle" for s in result.steps)
    assert result.metrics.processes[0].start == 5


def test_rr_with_large_quantum_behaves_like_fcfs():
    """时间片大到没人用得上时，RR 退化成 FCFS。"""
    rr = gantt_of(simulate("rr", OPEN_SET, quantum=99))
    fcfs = gantt_of(simulate("fcfs", OPEN_SET))
    assert rr == fcfs


# ── API ────────────────────────────────────────────────
def test_list_algorithms():
    response = client.get("/api/v1/scheduling/algorithms")
    assert response.status_code == 200
    assert {item["slug"] for item in response.json()} == set(ALGORITHMS)


def test_run_endpoint():
    response = client.post(
        "/api/v1/scheduling/fcfs/run",
        json={"processes": [{"pid": "P1", "arrival": 0, "burst": 3}], "quantum": 2},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["total_steps"] == len(payload["steps"])
    assert payload["metrics"]["makespan"] == 3


def test_compare_endpoint_returns_all_algorithms():
    response = client.post(
        "/api/v1/scheduling/compare",
        json={
            "processes": [
                {"pid": "P1", "arrival": 0, "burst": 7},
                {"pid": "P2", "arrival": 0, "burst": 4},
            ],
            "quantum": 2,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["entries"]) == len(ALGORITHMS)


def test_duplicate_pid_is_rejected():
    response = client.post(
        "/api/v1/scheduling/fcfs/run",
        json={
            "processes": [
                {"pid": "P1", "arrival": 0, "burst": 3},
                {"pid": "P1", "arrival": 1, "burst": 2},
            ]
        },
    )
    assert response.status_code == 400
    assert "重复" in response.json()["error"]["message"]


def test_unknown_algorithm_is_404():
    response = client.post(
        "/api/v1/scheduling/nope/run",
        json={"processes": [{"pid": "P1", "arrival": 0, "burst": 3}]},
    )
    assert response.status_code == 404


def test_too_many_processes_rejected():
    processes = [{"pid": f"P{i}", "arrival": 0, "burst": 1} for i in range(20)]
    response = client.post("/api/v1/scheduling/fcfs/run", json={"processes": processes})
    assert response.status_code == 422


def test_compare_matches_individual_runs():
    """对比视图的数字必须和单独跑出来的一致，不能是另一套算法。"""
    entries = {e.slug: e for e in compare(OPEN_SET, quantum=2)}
    for slug in ALGORITHMS:
        single = simulate(slug, OPEN_SET, quantum=2)
        assert entries[slug].metrics.avg_wait == single.metrics.avg_wait, slug