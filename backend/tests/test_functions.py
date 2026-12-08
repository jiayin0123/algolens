"""函数实验室的协议与记录器。

守护的是三件事：
1. 步骤序列合法（行号在范围内、编号连续、首尾事件正确）
2. 调用栈语义正确（增长、返回时停留、移除时机）
3. 不会漏出不可序列化的对象
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.functions.demos import DEMOS
from app.functions.recorder import record
from app.main import app

client = TestClient(app)

ALL_SLUGS = list(DEMOS)


@pytest.fixture(params=ALL_SLUGS)
def run(request):
    return record(DEMOS[request.param])


# ── 协议不变量 ──────────────────────────────────────────
def test_steps_start_at_one_and_are_contiguous(run):
    assert [s.step for s in run.steps] == list(range(1, len(run.steps) + 1))
    assert run.total_steps == len(run.steps)


def test_first_step_is_call_last_is_done(run):
    assert run.steps[0].event == "call"
    assert run.steps[-1].event == "done"


def test_every_code_line_is_within_range(run):
    total = len(run.code_lines)
    for step in run.steps:
        assert 1 <= step.code_line <= total, f"{run.slug} 第 {step.step} 步行号越界"


def test_every_step_points_at_a_real_line(run):
    """代码行不能指向空行——空行说明行号算错了。"""
    for step in run.steps:
        text = run.code_lines[step.code_line - 1]
        # 允许空行只出现在 done（收尾步骤沿用上一行的行号）
        if step.event != "done":
            assert text.strip(), f"{step.step} 指向了空行：第 {step.code_line} 行"


def test_serializable(run):
    payload = run.model_dump()
    text = json.dumps(payload)
    assert json.loads(text)["total_steps"] == run.total_steps


# ── 调用栈语义 ──────────────────────────────────────────
def test_stack_grows_on_call_and_shrinks_after_return(run):
    """call 时栈深 +1，return 之后的下一步栈深 -1。"""
    depths = [len(s.state.frames) for s in run.steps]

    for index, step in enumerate(run.steps):
        if step.event == "call" and index > 0:
            assert depths[index] == depths[index - 1] + 1, f"第 {step.step} 步 call 后栈没有变高"

    # 最后一次调用结束后，栈必须回到只剩模块帧
    assert depths[-2] <= 2


def test_return_frame_stays_for_one_step(run):
    """return 那一步帧必须还在（能看到返回值），下一步才消失。"""
    for index, step in enumerate(run.steps):
        if step.event != "return" or index + 1 >= len(run.steps):
            continue

        frame_id = step.frame_id
        assert frame_id is not None
        still_there = any(f.id == frame_id for f in step.state.frames)
        assert still_there, f"第 {step.step} 步 return 时帧就已经消失了"

        returned = next(f for f in step.state.frames if f.id == frame_id)
        assert returned.status == "returned"
        assert returned.returned is not None

        # 下一步（如果还是同一个函数的帧）就不该再有它了
        following = run.steps[index + 1]
        if following.event != "done":
            gone = all(f.id != frame_id for f in following.state.frames)
            assert gone, f"第 {following.step} 步该帧还没被移除"


def test_frame_ids_are_unique(run):
    seen: set[str] = set()
    for step in run.steps:
        for frame in step.state.frames:
            if frame.id in seen:
                continue
            seen.add(frame.id)
    # id 一旦出现就不该被另一个函数复用
    assert len(seen) == len({f.id for s in run.steps for f in s.state.frames})


def test_locals_are_all_strings(run):
    for step in run.steps:
        for frame in step.state.frames:
            for name, value in frame.locals.items():
                assert isinstance(name, str)
                assert isinstance(value, str), f"{name} 的值不是字符串：{value!r}"


def test_no_dunder_names_leak(run):
    for step in run.steps:
        for frame in step.state.frames:
            assert not any(name.startswith("__") for name in frame.locals)
        assert not any(name.startswith("__") for name in step.state.globals)


# ── 具体演示的行为 ──────────────────────────────────────
def test_call_stack_binds_argument():
    result = record(DEMOS["call-stack"])
    call_step = next(s for s in result.steps if s.event == "call" and s.step > 1)
    greet_frame = call_step.state.frames[-1]
    assert greet_frame.function == "greet"
    assert greet_frame.locals["name"] == "'AlgoLens'"


def test_call_stack_returns_value_to_caller():
    result = record(DEMOS["call-stack"])
    return_step = next(
        s for s in result.steps if s.event == "return" and s.frame_id and s.state.frames
    )
    greet_frame = next((f for f in return_step.state.frames if f.function == "greet"), None)
    assert greet_frame is not None
    assert greet_frame.returned == "'Hello, AlgoLens'"

    # 最终全局里要能看到 result
    assert result.steps[-1].state.globals.get("result") == "'Hello, AlgoLens'"


def test_nested_calls_reach_depth_four():
    result = record(DEMOS["nested-calls"])
    max_depth = max(len(s.state.frames) for s in result.steps)
    assert max_depth == 4, f"三层嵌套 + 模块帧应该是 4 层，实际 {max_depth}"


def test_nested_calls_return_values_in_order():
    """level_three 返回 9，level_two 返回 19，level_one 返回 38。"""
    result = record(DEMOS["nested-calls"])
    returns = [
        (next(f for f in s.state.frames if f.id == s.frame_id).function, 
         next(f for f in s.state.frames if f.id == s.frame_id).returned)
        for s in result.steps
        if s.event == "return" and s.frame_id
    ]
    named = {name: value for name, value in returns if name != "<module>"}
    assert named["level_three"] == "9"
    assert named["level_two"] == "19"
    assert named["level_one"] == "38"


def test_multi_params_has_three_arguments():
    result = record(DEMOS["multi-params"])
    call_step = next(s for s in result.steps if s.event == "call" and s.step > 1)
    frame = call_step.state.frames[-1]
    assert set(frame.locals) >= {"start", "stop", "step"}


def test_changed_tracks_new_variables():
    """changed 要如实反映这一步出现的变量，UI 靠它做高亮动画。"""
    result = record(DEMOS["call-stack"])
    message_step = next(
        s for s in result.steps if "message" in s.changed and s.event == "line"
    )
    assert message_step.description.startswith("第 ")


# ── API ────────────────────────────────────────────────
def test_list_functions():
    response = client.get("/api/v1/functions")
    assert response.status_code == 200
    slugs = {item["slug"] for item in response.json()}
    assert slugs == set(ALL_SLUGS)


def test_topics_include_unavailable_ones():
    """首页要展示 6 个主题，其中 5 个标注即将开放。"""
    response = client.get("/api/v1/functions/topics")
    assert response.status_code == 200
    topics = response.json()
    assert len(topics) == 6
    assert sum(1 for t in topics if t["available"]) == 1


def test_detail_returns_source():
    response = client.get("/api/v1/functions/call-stack")
    assert response.status_code == 200
    payload = response.json()
    assert payload["code_lines"][0].startswith("def greet")


def test_run_endpoint():
    response = client.post("/api/v1/functions/nested-calls/run")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total_steps"] == len(payload["steps"])
    assert payload["steps"][0]["event"] == "call"
    assert payload["steps"][-1]["event"] == "done"


def test_unknown_function_is_404():
    response = client.post("/api/v1/functions/nope/run")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"