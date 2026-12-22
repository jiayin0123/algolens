"""不变量 I1–I8（见 docs/ARCHITECTURE.md §5.2）。

参数化覆盖**注册表里的每一个算法**：新增算法只要注册，就自动接受全部护栏。
"""

from __future__ import annotations

import json
import re

import pytest

from app.algorithms.registry import list_specs
from app.schemas.run import RunResponse
from app.services.executor import execute

# 只认"函数调用"，不认属性访问（trace.items 不是一次追踪）
TRACE_CALL = re.compile(r"trace\.\w+\(")

CASES = [
    [5, 3],
    [2, 1, 4],
    [42, 17, 63, 8, 91, 35, 74, 26],
    [1, 2, 3, 4, 5],
    [5, 4, 3, 2, 1],
    [7, 7, 7, 7],
    [3, 1, 2],
    [999, 1],
]

# 每个算法允许出现的变量名，防止追踪器偷偷塞进来不该有的字段
ALLOWED_VARIABLES: dict[str, set[str]] = {
    "bubble-sort": {"n", "i", "j", "swapped"},
    "selection-sort": {"n", "i", "j", "min_idx"},
    "insertion-sort": {"n", "i", "j", "key"},
    "quick-sort": {"n", "lo", "hi", "i", "j", "p"},
    "merge-sort": {"n", "lo", "hi"},
    "binary-search": {"n", "lo", "hi", "mid", "target"},
    "stack": {"n", "i", "ch"},
    "queue": {"n", "k"},
    "linear-search": {"n", "i", "target"},
    "linked-list": {"n", "value"},
    "bst": {"n", "value", "target"},
    "red-black-tree": {"n", "value", "target"},
    "heap": {"n", "value"},
    "heap-sort": {"n"},
    "shell-sort": {"n"},
    "counting-sort": {"n"},
    "bfs": {"start", "nodes", "edges", "value"},
    "dfs": {"start", "nodes", "edges", "value"},
    "dijkstra": {"start", "nodes", "edges", "value"},
    "prim": {"start", "nodes", "edges", "weight"},
    "kruskal": {"start", "nodes", "edges", "weight"},
    "topological-sort": {"start", "nodes", "edges"},
    "bellman-ford": {"start", "nodes", "edges", "value"},
    "knapsack": {"capacity", "value"},
    "lcs": {"value"},
    "edit-distance": {"value"},
    "lis": {"value"},
    "matrix-chain": {"value"},
    "longest-palindrome": {"value"},
    "kmp": set(),
    "rabin-karp": {"pattern_hash", "window_hash"},
    "manacher": {"value"},
    "permutations": {"n"},
    "n-queens": set(),
    "combination-sum": set(),
    "activity-selection": {"value"},
    "huffman": set(),
    "hash-table": set(),
    "avl-tree": set(),
    "trie": set(),
    "segment-tree": set(),
    "fenwick-tree": {"value"},
    "union-find": set(),
    "floyd-warshall": set(),
    "tarjan-scc": {"start", "nodes", "edges", "value", "disc", "low"},
    "max-flow": {"start", "nodes", "edges", "flow"},
    "a-star": {"start", "nodes", "edges", "value", "g", "h"},
    "bipartite-matching": {"start", "nodes", "edges"},
    "islands": {"value"},
    "sliding-window-max": set(),
    "longest-unique-substring": {"value"},
    "max-subarray": {"value"},
    "climbing-stairs": {"value"},
    "house-robber": {"value"},
    "coin-change": {"value"},
    "unique-paths": {"value"},
    "subsets": set(),
    "generate-parentheses": set(),
    "lru-cache": {"value"},
}

# 非数组类算法：自己声明参数形状
NON_ARRAY_CASES: dict[str, list[dict]] = {
    "binary-search": [{"items": [1, 3, 5, 7, 9, 11], "target": 7}],
    "stack": [{"text": "{[()]}"}],
    "queue": [{"n": 6, "k": 3}],
    "linked-list": [{"items": [1, 2, 3]}],
    "bst": [{"items": [5, 2, 8, 1, 9]}],
    "red-black-tree": [{"items": [5, 2, 8, 1, 9], "target": 5}],
    "heap": [{"items": [3, 9, 2, 7, 5]}],
    "bfs": [{"edges": "A-B,A-C,B-D,C-D,D-E", "start": "A"}],
    "dfs": [{"edges": "A-B,A-C,B-D,C-D,D-E", "start": "A"}],
    "dijkstra": [{"edges": "A-B:4,A-C:2,B-C:1,B-D:5,C-D:8,C-E:10,D-E:2", "start": "A"}],
    "prim": [{"edges": "A-B:2,A-C:3,B-C:1,B-D:4,C-D:5", "start": "A"}],
    "kruskal": [{"edges": "A-B:2,A-C:3,B-C:1,B-D:4,C-D:5", "start": "A"}],
    "linear-search": [{"items": [5, 3, 8, 1], "target": 8}],
    "topological-sort": [{"edges": "A-B,A-C,B-D,C-D", "start": "A"}],
    "bellman-ford": [{"edges": "A-B:4,A-C:5,C-B:-3,B-D:2", "start": "A"}],
    "knapsack": [{"text": "2,3,4|3,4,5|5"}],
    "lcs": [{"text": "abcde|ace"}],
    "edit-distance": [{"text": "kitten|sitting"}],
    "lis": [{"items": [5, 2, 8, 1, 9]}],
    "matrix-chain": [{"items": [10, 20, 30, 40, 30]}],
    "longest-palindrome": [{"text": "babad"}],
    "kmp": [{"text": "ababcabab|abab"}],
    "rabin-karp": [{"text": "ababcabab|abab"}],
    "manacher": [{"text": "abacaba"}],
    "permutations": [{"items": [1, 2, 3]}],
    "n-queens": [{"text": "6"}],
    "combination-sum": [{"text": "2,3,6,7|7"}],
    "activity-selection": [{"text": "1-4,3-5,0-6,5-7,3-9,5-9,6-10,8-11,8-12,2-14"}],
    "huffman": [{"items": [5, 9, 12, 13, 16, 45]}],
    "hash-table": [{"items": [12, 25, 37, 43, 51, 62, 19]}],
    "avl-tree": [{"items": [10, 20, 30, 40, 50, 25]}],
    "trie": [{"text": "cat,car,dog"}],
    "segment-tree": [{"items": [5, 3, 8, 1, 9, 2]}],
    "fenwick-tree": [{"items": [3, 1, 4, 1, 5, 9, 2, 6]}],
    "union-find": [{"text": "1-2,2-3,4-5,1-5,3-5"}],
    "floyd-warshall": [
        {"edges": "A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2", "start": "A"}
    ],
    "tarjan-scc": [{"edges": "A-B,B-C,C-A,C-D,D-E,E-F,F-D", "start": "A"}],
    "max-flow": [{"edges": "S-A:3,S-B:2,A-B:1,A-T:2,B-T:3", "start": "S"}],
    "a-star": [{"edges": "A-B:1,A-C:4,B-C:2,B-D:5,C-D:1,D-E:3", "start": "A"}],
    "bipartite-matching": [{"edges": "U1-V1,U1-V2,U2-V1,U2-V3,U3-V2", "start": "U1"}],
    "islands": [{"text": "11000|11000|00100|00011"}],
    "sliding-window-max": [{"text": "1,3,-1,-3,5,3,6,7|3"}],
    "longest-unique-substring": [{"text": "abcabcbb"}],
    "max-subarray": [{"text": "-2,1,-3,4,-1,2,1,-5,4"}],
    "climbing-stairs": [{"text": "5"}],
    "house-robber": [{"items": [2, 7, 9, 3, 1]}],
    "coin-change": [{"text": "1,2,5|11"}],
    "unique-paths": [{"text": "3,7"}],
    "subsets": [{"items": [1, 2, 3]}],
    "generate-parentheses": [{"text": "3"}],
    "lru-cache": [{"text": "2|1,2,1,3,2,4"}],
}

# 节点类形态：集合字段叫 nodes，不是 items
NODE_KINDS = {"linked-list", "tree", "graph"}


def collection_of(state) -> list:
    """取出这一步的"数据集合"，数组/栈/队列是 items，链表/树是 nodes。"""
    return getattr(state, "nodes", None) or getattr(state, "items", [])


def values_of(state) -> list:
    """集合里的"值"序列。

    不同形态的取值字段不一样：数组取元素本身，树/链表节点取 .value，
    图的节点取 .label。这里统一，测试才不用关心形态。
    """
    collection = collection_of(state)
    if getattr(state, "kind", "") in NODE_KINDS:
        return [getattr(node, "value", None) or node.label for node in collection]
    return list(collection)


@pytest.fixture(params=list_specs(), ids=lambda spec: spec.slug)
def spec(request):
    return request.param


@pytest.fixture(params=CASES, ids=lambda case: f"n{len(case)}")
def case(request):
    return request.param


@pytest.fixture
def run(spec, case):
    if spec.slug in NON_ARRAY_CASES:
        params = spec.params_model(**NON_ARRAY_CASES[spec.slug][0])
        return execute(spec, params), list(getattr(params, "items", []) or [])

    items = case
    return execute(spec, spec.params_model(items=items)), items


def test_i1_first_init_last_done(run):
    response, _ = run
    assert response.steps[0].event_type == "init"
    assert response.steps[-1].event_type == "done"


def test_i2_step_numbers_contiguous(run):
    response, _ = run
    assert [step.step for step in response.steps] == list(range(1, len(response.steps) + 1))


def test_i3_every_state_is_an_independent_snapshot(run, spec):
    response, case = run
    # 核心不变量：每一帧的集合都是独立对象，改一帧不会污染其它帧
    collections = [collection_of(step.state) for step in response.steps]
    assert len({id(items) for items in collections}) == len(collections)

    # 数组类算法的长度恒定；栈/队列/链表/树的规模本来就会变
    if spec.slug not in NON_ARRAY_CASES:
        assert all(len(items) == len(case) for items in collections)


def test_i4_code_line_in_range(run):
    response, _ = run
    total = len(response.code.lines)
    assert all(1 <= step.code_line <= total for step in response.steps)


def test_i5_code_line_points_at_a_tracer_call(run):
    response, _ = run
    for step in response.steps:
        line = response.code.lines[step.code_line - 1]
        assert TRACE_CALL.search(line), (
            f"{response.slug} 第 {step.step} 步指向了非追踪行：{line!r}"
        )


def test_i6_swap_steps_are_real_transpositions(run):
    response, _ = run
    previous = None
    for step in response.steps:
        current = values_of(step.state)
        if step.event_type == "swap" and previous is not None:
            assert sorted(current) == sorted(previous), "交换不应改变元素集合"
            diff = [i for i in range(len(previous)) if previous[i] != current[i]]
            assert len(diff) == 2, f"一次交换只能动两个位置，实际动了 {diff}"
        previous = current


def test_i7_variables_whitelisted(run, spec):
    response, _ = run
    allowed = ALLOWED_VARIABLES[spec.slug]
    for step in response.steps:
        assert set(step.variables) <= allowed, f"{spec.slug}: {step.variables}"


def test_i8_serializable_and_roundtrips(run):
    response, _ = run
    payload = response.model_dump()
    assert payload["total_steps"] == len(payload["steps"])
    text = json.dumps(payload)
    assert RunResponse.model_validate(json.loads(text)).total_steps == response.total_steps


def test_result_is_sorted(run, spec):
    response, case = run
    if spec.slug in NON_ARRAY_CASES:
        # 非数组类算法不改动数组；只要求结果里保留了算法自己的参数
        assert response.result, "结果不能为空"
        return
    assert response.result["items"] == sorted(case)
    assert response.steps[-1].state.items == sorted(case)
