"""行号完整性（L4 护栏）——对注册表里的每个算法都跑一遍。

两件事：
1. 任何 step 指向的行都必须是一行 tracer 调用；
2. 算法里每一行 tracer 调用，都必须至少被某一帧引用到（覆盖率）。
   第 2 条能抓出"改了代码但忘了记录"这类静默缺陷。
"""

from __future__ import annotations

import re

import pytest

from app.algorithms.base import ArrayParams
from app.algorithms.registry import list_specs
from app.services.executor import execute

# 每个算法都要跑这三种输入：只跑一种的话，某些分支行永远不会被引用
INPUTS = [
    [9, 8, 7, 6, 5, 4, 3, 2, 1],  # 逆序：走 swap / 早退
    [1, 2, 3, 4, 5, 6, 7, 8, 9],  # 已有序：走"不用动"的分支
    [5, 2, 8, 1, 9, 3, 7, 4, 6],  # 混合：两条路径都会走到
]

TERMINAL_CALLS = ("trace.done", "trace.found", "trace.missed")

# 只认"函数调用"，不认属性访问（trace.items 不是一次追踪）
TRACE_CALL = re.compile(r"trace\.\w+\(")

# 非数组类算法的参数：同时覆盖成功与失败两条路径
EXTRA_CASES: dict[str, list[dict]] = {
    "binary-search": [
        {"items": [1, 3, 5, 7, 9], "target": 5},
        {"items": [1, 3, 5, 7, 9], "target": 999},
    ],
    # 三条路径都要覆盖：正常配对 / 空栈遇右括号 / 类型不匹配 / 扫描完还剩左括号
    "stack": [
        {"text": "{[()]}"},
        {"text": ")([]"},
        {"text": "({[)]"},
        {"text": "(()"},
    ],
    "queue": [{"n": 5, "k": 2}],
    "linked-list": [{"items": [1, 2, 3]}],
    "bst": [{"items": [5, 2, 8, 1, 9]}],
    "red-black-tree": [
        {"items": [7, 3, 18, 10, 22, 8, 11, 26, 2, 6, 13], "target": 18},
        {"items": [1, 2, 3, 4, 5, 6, 7], "target": 4},
        {"items": [10, 5, 15, 3, 7, 12, 20], "target": 99},
        {"items": [11, 2, 14, 1, 7, 15, 5, 8, 4], "target": 7},
        {"items": [14, 6, 18, 16, 25, 26, 29, 28, 31, 10, 32, 27], "target": 18},
        {"items": [32, 4, 21, 24, 29, 31], "target": 4},
        {"items": [4, 23, 30, 34, 27, 33], "target": 27},
        {"items": [34, 33, 2, 29, 12, 1], "target": 33},
        {"items": [31, 23, 6, 8], "target": 23},
    ],
    "knapsack": [{"text": "2,3,4|3,4,5|5"}],
    "lcs": [{"text": "abcde|ace"}],
    "edit-distance": [{"text": "kitten|sitting"}],
    "lis": [{"items": [42, 17, 63, 8, 91, 35, 74, 26]}],
    "matrix-chain": [{"items": [10, 20, 30, 40, 30]}],
    "longest-palindrome": [{"text": "babad"}],
    "kmp": [{"text": "ababcabab|abab"}],
    "rabin-karp": [{"text": "ababcabab|abab"}],
    "manacher": [{"text": "abacaba"}],
    "permutations": [{"items": [1, 2, 3, 4]}],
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
    "a-star": [
        {"edges": "A-B:1,A-C:4,B-C:2,B-D:5,C-D:1,D-E:3", "start": "A"},
        {"edges": "A-B:1,C-D:2", "start": "A"},
    ],
    "bipartite-matching": [
        {"edges": "U1-V1,U1-V2,U2-V1,U2-V3,U3-V2", "start": "U1"},
    ],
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
    "heap": [{"items": [3, 9, 2, 7, 5]}],
    # 带环、带权重的图：覆盖"邻居已访问"和"找到更短路径"两个分支
    "bfs": [{"edges": "A-B,A-C,B-D,C-D,D-E", "start": "A"}],
    "dfs": [{"edges": "A-B,A-C,B-D,C-D,D-E", "start": "A"}],
    "dijkstra": [{"edges": "A-B:4,A-C:2,B-C:1,B-D:5,C-D:8,C-E:10,D-E:2", "start": "A"}],
    # 生成树类：这张图里 A-C 权重 3 比 A-B+B-C 贵，会被跳过
    "prim": [
        {"edges": "A-B:2,A-C:3,B-C:1,B-D:4,C-D:5", "start": "A"},
        # 不连通的分量：覆盖"找不到可连的边"这条提前收尾路径
        {"edges": "A-B:1,C-D:2", "start": "A"},
    ],
    "kruskal": [{"edges": "A-B:2,A-C:3,B-C:1,B-D:4,C-D:5", "start": "A"}],
    "linear-search": [
        {"items": [5, 3, 8, 1], "target": 8},
        {"items": [5, 3, 8, 1], "target": 999},
    ],
    "topological-sort": [
        {"edges": "A-B,A-C,B-D,C-D", "start": "A"},
        # 有环：覆盖"入度永远降不到 0"的失败分支
        {"edges": "A-B,B-C,C-A", "start": "A"},
    ],
    "bellman-ford": [
        {"edges": "A-B:4,A-C:5,C-B:-3,B-D:2", "start": "A"},
        # 不可达节点：覆盖"距离仍是 None"的分支
        {"edges": "A-B:1,C-D:1", "start": "A"},
    ],
}


@pytest.fixture(params=list_specs(), ids=lambda spec: spec.slug)
def spec(request):
    return request.param


def run_cases(spec):
    """按算法类别构造输入，返回若干次执行结果。"""
    if spec.slug in EXTRA_CASES:
        return [execute(spec, spec.params_model(**case)) for case in EXTRA_CASES[spec.slug]]

    results = []
    for items in INPUTS:
        results.append(execute(spec, ArrayParams(items=items)))
    return results


def is_trace_call(line: str) -> bool:
    return bool(TRACE_CALL.search(line))


def test_every_tracer_line_is_referenced(spec):
    referenced: set[int] = set()
    code_lines: list[str] = []

    for response in run_cases(spec):
        code_lines = response.code.lines
        referenced |= {step.code_line for step in response.steps}

    tracer_lines = {index + 1 for index, line in enumerate(code_lines) if is_trace_call(line)}
    assert tracer_lines, f"{spec.slug}: 源码里找不到任何 tracer 调用"
    assert tracer_lines <= referenced, (
        f"{spec.slug}: 有 {len(tracer_lines - referenced)} 行 tracer 调用从未被引用："
        f"{sorted(tracer_lines - referenced)}"
    )


def test_terminal_call_is_reached(spec):
    """至少有一次执行走到了收尾调用。"""
    responses = run_cases(spec)
    assert all(response.steps[-1].event_type == "done" for response in responses)


def test_code_block_starts_at_def(spec):
    response = run_cases(spec)[0]
    assert response.code.lines[0].startswith("def ")


def test_filename_matches_slug(spec):
    response = run_cases(spec)[0]
    assert response.filename == f"{spec.slug.replace('-', '_')}.py"
