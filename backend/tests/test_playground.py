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


# ── 形态识别：静态操作语义 + 运行时类型 ──────────────────────
def last_views(code: str) -> list[dict]:
    payload = run(code)
    return payload["steps"][-1]["views"]


def test_deque_is_a_queue():
    views = last_views("from collections import deque\nq = deque([1, 2, 3])\nq.popleft()\n")
    assert views[0]["state"]["kind"] == "queue"


def test_list_with_append_and_pop_is_a_stack():
    code = "st = []\nfor i in range(3):\n    st.append(i)\nst.pop()\n"
    assert last_views(code)[0]["state"]["kind"] == "stack"


def test_list_with_pop_head_is_a_queue():
    code = "q = []\nq.append(1)\nq.append(2)\nq.pop(0)\n"
    assert last_views(code)[0]["state"]["kind"] == "queue"


def test_append_only_list_stays_an_array():
    code = "xs = []\nfor i in range(3):\n    xs.append(i)\n"
    assert last_views(code)[0]["state"]["kind"] == "array"


def test_set_is_rendered_as_set():
    code = "seen = set()\nfor x in [3, 1, 3]:\n    seen.add(x)\n"
    views = last_views(code)
    assert views[0]["state"]["kind"] == "set"
    assert views[0]["state"]["items"] == [1, 3]


def test_string_is_rendered_as_text():
    views = last_views('s = "algo"\nt = s[::-1]\n')
    kinds = [view["state"]["kind"] for view in views]
    assert "text" in kinds
    text = next(view["state"] for view in views if view["state"]["kind"] == "text")
    assert text["chars"][:4] == ["a", "l", "g", "o"]


def test_plain_object_becomes_attribute_table():
    code = """
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Point(1, 2)
"""
    views = last_views(code)
    table = next(view["state"] for view in views if view["state"]["col_labels"] == ["属性", "值"])
    assert table["rows"] == [["x", 1], ["y", 2]]


def test_nary_tree_from_children_list():
    code = """
class Node:
    def __init__(self, val):
        self.val = val
        self.children = []

root = Node("root")
for name in ["a", "b", "c"]:
    root.children.append(Node(name))
"""
    views = last_views(code)
    tree = next(view["state"] for view in views if view["state"]["kind"] == "tree")
    assert tree["nodes"][0]["id"] == "root"
    assert len(tree["nodes"]) == 4
    assert tree["nodes"][0]["children"] == [
        "root.children[0]",
        "root.children[1]",
        "root.children[2]",
    ]


def test_dict_node_tree():
    views = last_views(
        'tree = {"val": 1, "children": [{"val": 2, "children": []}, {"val": 3, "children": []}]}\n'
    )
    tree = views[0]["state"]
    assert tree["kind"] == "tree"
    assert tree["nodes"][0]["children"] == ["root.children[0]", "root.children[1]"]


# ── 多视图 ──────────────────────────────────────────────────
BFS_CODE = """
adj = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
queue = ["A"]
seen = set()
while queue:
    node = queue.pop(0)
    if node in seen:
        continue
    seen.add(node)
    queue.extend(adj[node])
"""


def test_views_list_the_graph_queue_and_seen():
    views = last_views(BFS_CODE)
    names = [view["name"] for view in views]
    assert names[0] == "adj"
    assert set(names[1:]) >= {"queue", "seen"}
    assert views[0]["role"] == "main"
    assert all(view["role"] == "extra" for view in views[1:])


def test_main_view_matches_viz_fields():
    payload = run(BFS_CODE)
    step = payload["steps"][-1]
    assert step["views"][0]["state"] == step["viz"]
    assert step["viz_name"] == step["views"][0]["name"]


def test_views_are_capped_at_four():
    code = "\n".join(f"v{i} = [{i}, {i + 1}]" for i in range(8)) + "\n"
    assert len(last_views(code)) <= 4


def test_same_object_under_two_names_is_drawn_once():
    payload = run("a = [1, 2, 3]\nb = a\n")
    names = [view["name"] for view in payload["steps"][-1]["views"]]
    assert len(names) == 1, names


def test_show_overrides_multi_view():
    payload = run("a = [1]\nb = [2]\nshow(b, name=\"b\")\n")
    views = payload["steps"][-1]["views"]
    assert len(views) == 1
    assert views[0]["name"] == "b"


def test_text_does_not_crowd_out_real_structures():
    payload = run("xs = [3, 1, 2]\ns = \"hello\"\n")
    kinds = [view["state"]["kind"] for view in payload["steps"][-1]["views"]]
    assert kinds[0] == "array"
    assert "text" not in kinds


# ── 粘贴算法页的源码（带 trace.* 埋点） ──────────────────────
INSTRUMENTED_QUICK_SORT = '''def quick_sort(items: list[int], trace: Tracer):
    def partition(lo, hi):
        pivot = items[hi]
        trace.pivot(hi, lo=lo, hi=hi)
        i = lo - 1
        for j in range(lo, hi):
            trace.compare(j, hi, i=i, j=j)
            if items[j] <= pivot:
                i += 1
                items[i], items[j] = items[j], items[i]
                if i != j:
                    trace.swap(i, j, i=i, j=j)
        items[i + 1], items[hi] = items[hi], items[i + 1]
        if i + 1 != hi:
            trace.swap(i + 1, hi, i=i + 1, hi=hi)
        return i + 1
    def sort(lo, hi):
        if lo >= hi:
            return
        trace.focus(lo, hi, lo=lo, hi=hi)
        p = partition(lo, hi)
        trace.mark([p], p=p)
        sort(lo, p - 1)
        sort(p + 1, hi)
    trace.init()
    sort(0, len(items) - 1)
    trace.done(marks=range(len(items)))
'''


def test_instrumented_source_runs_with_tracer():
    """算法页那段源码粘贴过来必须能跑：Tracer 是注入的替身。"""
    payload = run(INSTRUMENTED_QUICK_SORT)
    assert payload["error"] is None
    assert payload["total_steps"] > 50


def test_instrumented_source_is_auto_called():
    payload = run(INSTRUMENTED_QUICK_SORT)
    assert payload["auto_call"] == "quick_sort([5, 2, 9, 1, 5, 6])"


def test_instrumented_source_produces_semantic_highlights():
    payload = run(INSTRUMENTED_QUICK_SORT)
    kinds = {highlight["kind"] for step in payload["steps"] for highlight in step["highlights"]}
    assert {"compare", "swap", "pivot", "sorted"} <= kinds


def test_instrumented_source_ends_sorted():
    payload = run(INSTRUMENTED_QUICK_SORT)
    last = payload["steps"][-1]
    assert last["viz"]["kind"] == "array"
    assert last["viz"]["items"] == [1, 2, 5, 5, 6, 9]


def test_focus_becomes_array_span():
    payload = run(INSTRUMENTED_QUICK_SORT)
    spans = [step["viz"].get("span") for step in payload["steps"] if step["viz"]]
    assert any(span for span in spans), "trace.focus 应该映射成数组区间"


def test_tracer_is_never_a_view():
    payload = run(INSTRUMENTED_QUICK_SORT)
    names = {view["name"] for step in payload["steps"] for view in step["views"]}
    assert "trace" not in names


def test_no_auto_call_when_code_calls_itself():
    code = "def bubble(items):\n    return sorted(items)\n\nprint(bubble([3, 1]))\n"
    payload = run(code)
    assert payload["auto_call"] is None


def test_no_auto_call_for_helper_without_entry_param_name():
    payload = run("def helper(x):\n    return x\n")
    assert payload["auto_call"] is None
    assert payload["error"] is None


def test_auto_call_failure_is_reported():
    payload = run("def solve(items):\n    return items[99]\n")
    assert payload["auto_call"] == "solve([5, 2, 9, 1, 5, 6])"
    assert payload["error"]["type"] == "IndexError"
    assert "自动调用" in payload["error"]["message"]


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
