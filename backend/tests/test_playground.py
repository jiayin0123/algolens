"""自定义代码区（playground）的护栏。

这里测的不是"代码跑得对"，而是**在跑错的时候系统还站得住**：
死循环要停、死递归要报、越权导入要拦、输出要收住。
"""

from __future__ import annotations

import time

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.playground import limits

client = TestClient(app)

BUBBLE = """
def bubble(a):
    n = len(a)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a

data = [5, 2, 9, 1]
bubble(data)
print(data)
"""


@pytest.fixture(autouse=True)
def fresh_limits():
    """每个用例都从"没人请求过"开始，避免 20 次/分钟的上限让测试互相干扰。"""
    with limits._lock:  # noqa: SLF001 - 测试需要把计数清零
        limits._hits.clear()
    yield
    limits.release()  # 万一某个用例中途失败，别把槽位漏掉


def run(code: str, **options) -> dict:
    response = client.post("/api/v1/playground/run", json={"code": code, "options": options})
    assert response.status_code == 200, response.text
    return response.json()


# ── 基本执行 ────────────────────────────────────────────────
def test_hello_world_runs_and_captures_output():
    payload = run('print("hello AlgoLens")\n')
    assert payload["total_steps"] == len(payload["steps"])
    assert payload["output"] == ["hello AlgoLens"]
    assert payload["error"] is None
    assert payload["steps"][-1]["event"] == "done"


def test_plain_script_has_no_visualization():
    payload = run('print("hello AlgoLens")\n')
    assert all(step["viz"] is None for step in payload["steps"])


def test_code_lines_match_request():
    code = "x = 1\nprint(x)\n"
    payload = run(code)
    assert payload["code_lines"] == ["x = 1", "print(x)"]


def test_steps_numbered_and_lines_in_range():
    payload = run(BUBBLE)
    total_lines = len(payload["code_lines"])
    steps = payload["steps"]
    assert [step["step"] for step in steps] == list(range(1, len(steps) + 1))
    assert all(1 <= step["code_line"] <= total_lines for step in steps)


def test_frames_and_changed_names():
    payload = run("a = 1\nb = a + 1\n")
    # line 事件发生在这行执行**之前**，所以 b 要到下一步才出现在 changed 里
    first = next(s for s in payload["steps"] if s["event"] == "line" and s["code_line"] == 2)
    assert "a" in first["globals"] or "a" in first["frames"][0]["locals"]
    assert any("b" in step["changed"] for step in payload["steps"])


# ── 可视化推断 ──────────────────────────────────────────────
def test_array_inference_and_swap_highlights():
    payload = run(BUBBLE)
    kinds = {step["viz"]["kind"] for step in payload["steps"] if step["viz"]}
    assert kinds == {"array"}

    swapped = [step for step in payload["steps"] if step["highlights"]]
    assert swapped, "排序过程中应该至少有一处自动高亮"
    targets = {h["kind"] for step in swapped for h in step["highlights"]}
    assert "swap" in targets or "active" in targets

    last = payload["steps"][-1]["viz"]
    assert last["items"] == [1, 2, 5, 9]
    assert payload["steps"][-1]["viz_name"] == "data"


def test_matrix_inference():
    code = """
dp = [[0] * 3 for _ in range(2)]
for i in range(2):
    for j in range(3):
        dp[i][j] = i * j
"""
    payload = run(code)
    last = payload["steps"][-1]["viz"]
    assert last["kind"] == "matrix"
    assert last["rows"] == [[0, 0, 0], [0, 1, 2]]


def test_graph_inference_from_adjacency():
    code = """
adj = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
seen = []
queue = ["A"]
while queue:
    node = queue.pop(0)
    seen.append(node)
    queue.extend(adj[node])
"""
    payload = run(code)
    graph_steps = [s for s in payload["steps"] if s["viz"] and s["viz"]["kind"] == "graph"]
    assert graph_steps, "邻接表应该被认成图"
    graph = graph_steps[-1]["viz"]
    assert {node["id"] for node in graph["nodes"]} == {"A", "B", "C", "D"}
    assert len(graph["edges"]) == 4


def test_tree_inference_from_node_objects():
    code = """
class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None

root = Node(4)
root.left = Node(2)
root.right = Node(6)
"""
    payload = run(code)
    tree = payload["steps"][-1]["viz"]
    assert tree["kind"] == "tree"
    assert tree["root"] == "root"
    assert [node["value"] for node in tree["nodes"]] == [4, 2, 6]
    assert tree["nodes"][0]["left"] == "root.left"


def test_linked_list_inference():
    code = """
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

head = Node(1, Node(2, Node(3)))
"""
    payload = run(code)
    linked = payload["steps"][-1]["viz"]
    assert linked["kind"] == "linked-list"
    assert [node["value"] for node in linked["nodes"]] == [1, 2, 3]


def test_dict_of_numbers_becomes_table():
    payload = run('counts = {"a": 1, "b": 2, "c": 3}\n')
    table = payload["steps"][-1]["viz"]
    assert table["kind"] == "matrix"
    assert table["col_labels"] == ["键", "值"]
    assert table["rows"][0] == ["'a'", 1]


def test_show_pins_the_value_and_names_it():
    code = """
data = [3, 1, 2]
other = [9, 9, 9]
show(data, name="data")
"""
    payload = run(code)
    named = [s for s in payload["steps"] if s["viz_name"] == "data"]
    assert named, "show() 之后应该一直画 data"
    assert all(s["viz"]["items"] == [3, 1, 2] for s in named)


def test_mark_adds_explicit_highlight():
    code = """
data = [3, 1, 2]
show(data)
mark(0, kind="compare")
"""
    payload = run(code)
    compare = [
        step
        for step in payload["steps"]
        if any(h["kind"] == "compare" and h["target"] == "array[0]" for h in step["highlights"])
    ]
    assert compare, "mark() 的高亮应该出现在下一步"


def test_show_rejects_unknown_shape():
    payload = run('show([1, 2], as_="nope")\n')
    assert payload["error"]["type"] == "ValueError"


# ── 失败路径 ────────────────────────────────────────────────
def test_syntax_error_reports_line():
    payload = run("def f(:\n    pass\n")
    error = payload["error"]
    assert error["type"] == "SyntaxError"
    assert error["line"] == 1
    assert payload["steps"][-1]["event"] == "error"
    assert payload["steps"][-1]["code_line"] == 1


def test_runtime_error_reports_line_and_keeps_earlier_steps():
    payload = run("a = [1]\nprint(a[5])\n")
    error = payload["error"]
    assert error["type"] == "IndexError"
    assert error["line"] == 2
    assert error["detail"] == "print(a[5])"
    assert payload["steps"][-1]["event"] == "error"


@pytest.mark.parametrize("code", ["import os\n", "from socket import socket\n", "import sys\n"])
def test_import_whitelist_blocks_dangerous_modules(code):
    payload = run(code)
    assert payload["error"]["type"] == "ImportError"
    assert "不允许 import" in payload["error"]["message"]


def test_allowed_imports_work():
    payload = run("import math\nimport heapq\nprint(math.floor(2.7))\n")
    assert payload["error"] is None
    assert payload["output"] == ["2"]


@pytest.mark.parametrize("code", ['open("x.txt")', "eval('1+1')", "exec('x=1')"])
def test_dangerous_builtins_are_absent(code):
    payload = run(code + "\n")
    assert payload["error"]["type"] == "NameError"


def test_dunder_import_is_intercepted():
    """__import__ 还在，但被换成了白名单版本——比直接删掉更可控。"""
    payload = run("__import__('os')\n")
    assert payload["error"]["type"] == "ImportError"


def test_infinite_loop_is_cut_off_quickly():
    started = time.perf_counter()
    payload = run("i = 0\nwhile True:\n    i += 1\n", max_steps=120)
    spent = time.perf_counter() - started

    assert spent < 10, f"死循环没有被及时打断：{spent:.1f}s"
    assert payload["truncated"] is True
    assert payload["total_steps"] == 120


def test_deep_recursion_reports_recursion_error():
    payload = run("def f(n):\n    return f(n + 1)\nf(0)\n")
    assert payload["error"]["type"] == "RecursionError"
    assert payload["truncated"] is True


def test_print_without_newline_is_still_captured():
    payload = run('print("no newline", end="")\n')
    assert payload["output"] == ["no newline"]


def test_large_output_is_truncated_not_dropped():
    payload = run('for i in range(500):\n    print(i)\n', max_steps=1500)
    assert len(payload["output"]) <= 200
    assert payload["output"][0] == "0"


def test_output_is_a_snapshot_per_step():
    """回退到第 3 步时不该看到第 10 步的输出。"""
    payload = run('print("one")\nprint("two")\n')
    lengths = [len(step["output"]) for step in payload["steps"]]
    assert lengths == sorted(lengths), "输出只应该累加"
    assert lengths[0] <= lengths[-1]


# ── 值清洗 ──────────────────────────────────────────────────
def test_nan_and_infinity_are_serializable():
    payload = run("import math\nxs = [float('nan'), float('inf'), 1.5]\n")
    items = payload["steps"][-1]["viz"]["items"]
    assert items == ["nan", "inf", 1.5]


def test_cycles_do_not_hang_serialization():
    payload = run("a = []\na.append(a)\n")
    assert payload["error"] is None


def test_huge_list_is_clipped():
    payload = run("xs = list(range(5000))\n")
    items = payload["steps"][-1]["viz"]["items"]
    assert len(items) <= 48


# ── 输入校验 ────────────────────────────────────────────────
def test_empty_code_rejected():
    response = client.post("/api/v1/playground/run", json={"code": ""})
    assert response.status_code == 422


def test_code_too_long_rejected():
    response = client.post("/api/v1/playground/run", json={"code": "x = 1\n" * 2000})
    assert response.status_code == 422


def test_max_steps_out_of_range_rejected():
    response = client.post(
        "/api/v1/playground/run",
        json={"code": "x = 1\n", "options": {"max_steps": 0}},
    )
    assert response.status_code == 422


def test_error_envelope_matches_house_style():
    response = client.post("/api/v1/playground/run", json={"code": ""})
    assert set(response.json()["error"]) == {"code", "message", "field", "hint"}


# ── 限流 ────────────────────────────────────────────────────
def test_rate_limit_trips_after_budget():
    with limits._lock:  # noqa: SLF001
        limits._hits.clear()
    for _ in range(limits.MAX_PER_WINDOW):
        limits.acquire("1.2.3.4")
        limits.release()
    with pytest.raises(limits.RateLimited):
        limits.acquire("1.2.3.4")


def test_slots_are_released_after_execution():
    run("x = 1\n")
    assert limits.snapshot()["free_slots"] == limits.MAX_CONCURRENT


def test_busy_response_when_all_slots_taken():
    limits.acquire("9.9.9.9")
    limits.acquire("9.9.9.9")
    try:
        response = client.post("/api/v1/playground/run", json={"code": "x = 1\n"})
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "PLAYGROUND_BUSY"
    finally:
        limits.release()
        limits.release()
