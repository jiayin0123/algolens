"""第二批 24 个算法的关键结果测试。"""

from __future__ import annotations

from app.algorithms.registry import get_spec
from app.services.executor import execute


def run(slug: str, **kwargs):
    spec = get_spec(slug)
    return execute(spec, spec.params_model(**kwargs))


def test_dp_results():
    assert run("knapsack", text="2,3,4|3,4,5|5").steps[-1].state.rows[-1][-1] == 7
    assert run("lcs", text="abcde|ace").steps[-1].state.rows[-1][-1] == 3
    assert run("edit-distance", text="kitten|sitting").steps[-1].state.rows[-1][-1] == 3
    assert run("lis", items=[10, 9, 2, 5, 3, 7, 101, 18]).steps[-1].state.rows[1][-1] == 4
    assert run("matrix-chain", items=[10, 20, 30, 40, 30]).steps[-1].state.rows[0][-1] == 30000
    assert "长度 3" in run("longest-palindrome", text="babad").steps[-1].description


def test_string_results():
    kmp = run("kmp", text="ababcabab|abab")
    assert sum(step.event_type == "mark_sorted" for step in kmp.steps) == 2
    rabin_karp = run("rabin-karp", text="ababcabab|abab")
    assert sum(step.event_type == "mark_sorted" for step in rabin_karp.steps) == 2
    assert "长度 7" in run("manacher", text="abacaba").steps[-1].description


def test_backtracking_results():
    assert sum(step.event_type == "mark_sorted" for step in run("permutations", items=[1, 2, 3, 4]).steps) == 24
    assert sum(step.event_type == "mark_sorted" for step in run("n-queens", text="6").steps) == 4
    assert sum(step.event_type == "mark_sorted" for step in run("combination-sum", text="2,3,6,7|7").steps) == 2


def test_greedy_results():
    activity = run("activity-selection", text="1-4,3-5,0-6,5-7,3-9,5-9,6-10,8-11,8-12,2-14")
    assert activity.steps[-1].state.rows[-1][2] == "跳"
    assert sum(row[2] == "选" for row in activity.steps[-1].state.rows) == 3
    huffman = run("huffman", items=[5, 9, 12, 13, 16, 45]).steps[-1].state
    assert sum(node.value for node in huffman.nodes if node.left is None) == 100


def test_hash_table_keeps_collisions():
    state = run("hash-table", items=[12, 25, 37, 43, 51, 62, 19]).steps[-1].state
    values = sorted(value for row in state.rows for value in row if value != "")
    assert values == [12, 19, 25, 37, 43, 51, 62]
    assert 43 in state.rows[3] and 51 in state.rows[3] and 19 in state.rows[3]


def _inorder(state) -> list:
    by_id = {node.id: node for node in state.nodes}

    def walk(node_id):
        if node_id is None:
            return []
        node = by_id[node_id]
        return walk(node.left) + [node.value] + walk(node.right)

    return walk(state.root)


def test_avl_tree_is_balanced_and_sorted():
    state = run("avl-tree", items=[10, 20, 30, 40, 50, 25]).steps[-1].state
    assert _inorder(state) == [10, 20, 25, 30, 40, 50]
    assert all(node.badge is not None for node in state.nodes)


def test_trie_and_segment_tree():
    trie = run("trie", text="cat,car,dog").steps[-1].state
    assert len(trie.nodes) == 8
    segment = run("segment-tree", items=[5, 3, 8, 1, 9, 2]).steps[-1].state
    assert segment.nodes[0].value == 29


def test_fenwick_and_union_find():
    fenwick = run("fenwick-tree", items=[3, 1, 4, 1, 5, 9, 2, 6])
    assert "前缀和是 31" in fenwick.steps[-1].description
    union = run("union-find", text="1-2,2-3,4-5,1-5,3-5").steps[-1].state
    assert union.rows[0] == [1, 5]
    assert all(row[0] == 1 for row in union.rows)


def test_graph_results():
    floyd = run(
        "floyd-warshall",
        edges="A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2",
        start="A",
    )
    assert floyd.steps[-1].state.rows[0][4] == 10
    tarjan = run("tarjan-scc", edges="A-B,B-C,C-A,C-D,D-E,E-F,F-D", start="A")
    assert "2 个强连通分量" in tarjan.steps[-1].description
    flow = run("max-flow", edges="S-A:3,S-B:2,A-B:1,A-T:2,B-T:3", start="S")
    assert "最大流是 5" in flow.steps[-1].description
    astar = run("a-star", edges="A-B:1,A-C:4,B-C:2,B-D:5,C-D:1,D-E:3", start="A")
    assert "总权重 7" in astar.steps[-1].description
