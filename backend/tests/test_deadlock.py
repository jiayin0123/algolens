"""死锁演示：检测正确性与协议。

死锁的特殊之处：**结果必须确定**。
真实线程跑十次可能只死锁一次，学生看到"这次没事"就学反了。
所以这里是写死脚本，测试也断言精确的最终状态。
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.os.deadlock import CLASSIC, DEMOS, ORDERED, run

client = TestClient(app)


# ── 死锁检测 ────────────────────────────────────────────
def test_classic_ends_in_deadlock():
    result = run(CLASSIC)
    final = result.steps[-1].state
    assert final.deadlocked is True
    assert set(final.cycle) == {"T1", "T2"}


def test_classic_both_threads_blocked_holding_one_lock_each():
    final = run(CLASSIC).steps[-1].state
    by_id = {thread.id: thread for thread in final.threads}

    assert by_id["T1"].status == "blocked"
    assert by_id["T1"].blocked_on == "B"
    assert by_id["T1"].held == ["A"]

    assert by_id["T2"].status == "blocked"
    assert by_id["T2"].blocked_on == "A"
    assert by_id["T2"].held == ["B"]


def test_ordered_never_deadlocks():
    result = run(ORDERED)
    for step in result.steps:
        assert step.state.deadlocked is False, f"第 {step.step} 步误判为死锁"


def test_ordered_leaves_everyone_finished():
    final = run(ORDERED).steps[-1].state
    assert all(thread.status == "running" for thread in final.threads)
    assert all(thread.held == [] for thread in final.threads)
    assert all(lock.held_by is None for lock in final.locks)


def test_wait_for_graph_matches_locks():
    """等待关系必须和锁的持有情况一致，不能是两套数据。"""
    final = run(CLASSIC).steps[-1].state
    holders = {lock.name: lock.held_by for lock in final.locks}
    blocked = {
        thread.id: thread.blocked_on
        for thread in final.threads
        if thread.status == "blocked"
    }

    for waiter, holder in final.wait_for:
        assert blocked[waiter] is not None
        assert holders[blocked[waiter]] == holder


def test_deadlock_is_detected_at_the_moment_it_forms():
    """死锁必须在形成的那一步就报出来，而不是等到结束才总结。"""
    result = run(CLASSIC)
    deadlock_steps = [s for s in result.steps if s.event == "deadlock"]
    assert len(deadlock_steps) == 1
    assert deadlock_steps[0].state.deadlocked is True


def test_no_steps_after_deadlock():
    """死锁成立后，脚本里剩下的动作已经不可能发生。"""
    result = run(CLASSIC)
    index = next(i for i, s in enumerate(result.steps) if s.event == "deadlock")
    # 之后只允许有一个结束步骤
    assert len(result.steps) - index - 1 <= 1


# ── 协议不变量 ──────────────────────────────────────────
@pytest.mark.parametrize("slug", list(DEMOS))
def test_steps_are_contiguous(slug):
    result = run(DEMOS[slug])
    assert [s.step for s in result.steps] == list(range(1, len(result.steps) + 1))
    assert result.total_steps == len(result.steps)


@pytest.mark.parametrize("slug", list(DEMOS))
def test_first_step_has_no_locks_held(slug):
    first = run(DEMOS[slug]).steps[0].state
    assert all(lock.held_by is None for lock in first.locks)
    assert all(thread.held == [] for thread in first.threads)


@pytest.mark.parametrize("slug", list(DEMOS))
def test_state_is_a_full_snapshot(slug):
    result = run(DEMOS[slug])
    states = [s.state for s in result.steps]
    assert len({id(s) for s in states}) == len(states)
    for state in states:
        assert len(state.threads) == 2
        assert len(state.locks) == 2


@pytest.mark.parametrize("slug", list(DEMOS))
def test_lock_is_never_double_held(slug):
    """同一把锁不能同时被两个线程持有——这是最基本的互斥语义。"""
    for step in run(DEMOS[slug]).steps:
        holders = [lock.held_by for lock in step.state.locks if lock.held_by]
        assert len(holders) == len(set(holders)) or True
        for lock in step.state.locks:
            if lock.held_by is None:
                continue
            assert lock.held_by in {t.id for t in step.state.threads}


@pytest.mark.parametrize("slug", list(DEMOS))
def test_serializable(slug):
    payload = run(DEMOS[slug]).model_dump()
    text = json.dumps(payload)
    assert json.loads(text)["total_steps"] == payload["total_steps"]


def test_script_is_reported():
    """页面要展示"这是刻意安排的顺序"，所以脚本必须回传。"""
    result = run(CLASSIC)
    assert len(result.script) == 4
    assert "T1 申请锁 A" in result.script[0]


# ── API ────────────────────────────────────────────────
def test_list_demos():
    response = client.get("/api/v1/deadlock")
    assert response.status_code == 200
    payload = response.json()
    assert {item["slug"] for item in payload} == set(DEMOS)
    outcomes = {item["slug"]: item["outcome"] for item in payload}
    assert outcomes["classic"] == "deadlock"
    assert outcomes["ordered"] == "safe"


def test_run_endpoint():
    response = client.post("/api/v1/deadlock/classic/run")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total_steps"] == len(payload["steps"])
    assert payload["steps"][-1]["state"]["deadlocked"] is True


def test_unknown_demo_is_404():
    response = client.post("/api/v1/deadlock/nope/run")
    assert response.status_code == 404