from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from app.algorithms.base import (
    ArrayParams,
    BinarySearchParams,
    BracketParams,
    GraphParams,
    HeapParams,
    JosephusParams,
    PermutationParams,
    RedBlackParams,
    SequenceParams,
    Tracer,
    UniqueSequenceParams,
)
from app.algorithms.graph_algorithms import bfs, dfs, dijkstra, kruskal, prim
from app.algorithms.graph_more import bellman_ford, topological_sort
from app.algorithms.graphs import GraphTracer
from app.algorithms.expanded.backtracking import combination_sum, n_queens, permutations
from app.algorithms.expanded.data_structures import (
    avl_tree,
    fenwick,
    hash_table,
    segment_tree,
    trie,
    union_find,
)
from app.algorithms.expanded.dp import (
    edit_distance,
    knapsack,
    lcs,
    lis,
    longest_palindrome,
    matrix_chain,
)
from app.algorithms.expanded.greedy import activity_selection, huffman
from app.algorithms.expanded.graphs import a_star, floyd_warshall, max_flow, tarjan_scc
from app.algorithms.expanded.params import (
    ActivityParams,
    ArrayWindowParams,
    CoinChangeParams,
    CombinationSumParams,
    GridParams,
    IntListParams,
    KnapsackParams,
    LruParams,
    NQueensParams,
    PairParams,
    ParenthesesParams,
    StairParams,
    StringParams,
    TrieParams,
    TwoIntsParams,
    UnionFindParams,
)
from app.algorithms.expanded.leetcode import (
    bipartite_matching,
    climbing_stairs,
    coin_change,
    generate_parentheses,
    house_robber,
    islands,
    longest_unique_substring,
    lru_cache,
    max_subarray,
    sliding_window_max,
    subsets,
    unique_paths,
)
from app.algorithms.expanded.strings import kmp, manacher, rabin_karp
from app.algorithms.matrix import MatrixTracer
from app.algorithms.linear import QueueTracer, StackTracer
from app.algorithms.nodes import LinkedListTracer, TreeSnapshotTracer, TreeTracer
from app.algorithms.searching.binary import binary_search
from app.algorithms.searching.linear import linear_search
from app.algorithms.sorting.bubble import bubble_sort
from app.algorithms.sorting.counting import counting_sort
from app.algorithms.sorting.heap import heap_sort
from app.algorithms.sorting.insertion import insertion_sort
from app.algorithms.sorting.merge import merge_sort
from app.algorithms.sorting.quick import quick_sort
from app.algorithms.sorting.selection import selection_sort
from app.algorithms.sorting.shell import shell_sort
from app.algorithms.structures.bst import bst_insert
from app.algorithms.structures.red_black import RedBlackTracer, red_black_tree
from app.algorithms.structures.heap import heap_insert
from app.algorithms.structures.linked_list import reverse_list
from app.algorithms.structures.queue import josephus
from app.algorithms.structures.stack import bracket_match
from app.algorithms.trace_core import TraceCore
from app.core.errors import AlgorithmNotFound


@dataclass(frozen=True, slots=True)
class AlgorithmSpec:
    slug: str
    name: str
    category: str
    difficulty: str
    fn: Callable[..., None]
    params_model: type[BaseModel]
    filename: str
    # 每种形态记录器不同：数组需要 items，栈/队列只需要 fn 和步数上限
    make_tracer: Callable[[Callable[..., Any], list, int], TraceCore] = (
        lambda fn, items, max_steps: Tracer(fn, items, max_steps)
    )


def _linear_tracer(factory: type[TraceCore]) -> Callable[[Callable[..., Any], list, int], TraceCore]:
    return lambda fn, _items, max_steps: factory(fn, max_steps)


def _tree_tracer(layout: str) -> Callable[[Callable[..., Any], list, int], TraceCore]:
    return lambda fn, _items, max_steps: TreeTracer(fn, max_steps, layout=layout)


def _graph_tracer(directed: bool = False):
    return lambda fn, _items, max_steps: GraphTracer(fn, max_steps, directed=directed)


def _matrix_tracer():
    return lambda fn, _items, max_steps: MatrixTracer(fn, max_steps)


def _snapshot_tree_tracer():
    return lambda fn, _items, max_steps: TreeSnapshotTracer(fn, max_steps)


REGISTRY: dict[str, AlgorithmSpec] = {
    "bubble-sort": AlgorithmSpec(
        slug="bubble-sort",
        name="冒泡排序",
        category="sorting",
        difficulty="beginner",
        fn=bubble_sort,
        params_model=ArrayParams,
        filename="bubble_sort.py",
    ),
    "selection-sort": AlgorithmSpec(
        slug="selection-sort",
        name="选择排序",
        category="sorting",
        difficulty="beginner",
        fn=selection_sort,
        params_model=ArrayParams,
        filename="selection_sort.py",
    ),
    "insertion-sort": AlgorithmSpec(
        slug="insertion-sort",
        name="插入排序",
        category="sorting",
        difficulty="beginner",
        fn=insertion_sort,
        params_model=ArrayParams,
        filename="insertion_sort.py",
    ),
    "quick-sort": AlgorithmSpec(
        slug="quick-sort",
        name="快速排序",
        category="sorting",
        difficulty="intermediate",
        fn=quick_sort,
        params_model=ArrayParams,
        filename="quick_sort.py",
    ),
    "merge-sort": AlgorithmSpec(
        slug="merge-sort",
        name="归并排序",
        category="sorting",
        difficulty="intermediate",
        fn=merge_sort,
        params_model=ArrayParams,
        filename="merge_sort.py",
    ),
    "binary-search": AlgorithmSpec(
        slug="binary-search",
        name="二分查找",
        category="searching",
        difficulty="beginner",
        fn=binary_search,
        params_model=BinarySearchParams,
        filename="binary_search.py",
    ),
    "stack": AlgorithmSpec(
        slug="stack",
        name="栈",
        category="data-structures",
        difficulty="beginner",
        fn=bracket_match,
        params_model=BracketParams,
        filename="stack.py",
        make_tracer=_linear_tracer(StackTracer),
    ),
    "queue": AlgorithmSpec(
        slug="queue",
        name="队列",
        category="data-structures",
        difficulty="beginner",
        fn=josephus,
        params_model=JosephusParams,
        filename="queue.py",
        make_tracer=_linear_tracer(QueueTracer),
    ),
    "linked-list": AlgorithmSpec(
        slug="linked-list",
        name="链表",
        category="data-structures",
        difficulty="beginner",
        fn=reverse_list,
        params_model=SequenceParams,
        filename="linked_list.py",
        make_tracer=_linear_tracer(LinkedListTracer),
    ),
    "bst": AlgorithmSpec(
        slug="bst",
        name="二叉搜索树",
        category="data-structures",
        difficulty="intermediate",
        fn=bst_insert,
        params_model=UniqueSequenceParams,
        filename="bst.py",
        make_tracer=_tree_tracer("inorder"),
    ),
    "red-black-tree": AlgorithmSpec(
        slug="red-black-tree",
        name="红黑树",
        category="data-structures",
        difficulty="advanced",
        fn=red_black_tree,
        params_model=RedBlackParams,
        filename="red_black_tree.py",
        make_tracer=lambda fn, _items, max_steps: RedBlackTracer(fn, max_steps),
    ),
    "heap": AlgorithmSpec(
        slug="heap",
        name="堆",
        category="data-structures",
        difficulty="intermediate",
        fn=heap_insert,
        params_model=HeapParams,
        filename="heap.py",
        make_tracer=_tree_tracer("level"),
    ),
    "bfs": AlgorithmSpec(
        slug="bfs",
        name="广度优先搜索",
        category="graphs",
        difficulty="intermediate",
        fn=bfs,
        params_model=GraphParams,
        filename="bfs.py",
        make_tracer=_graph_tracer(),
    ),
    "dfs": AlgorithmSpec(
        slug="dfs",
        name="深度优先搜索",
        category="graphs",
        difficulty="intermediate",
        fn=dfs,
        params_model=GraphParams,
        filename="dfs.py",
        make_tracer=_graph_tracer(),
    ),
    "dijkstra": AlgorithmSpec(
        slug="dijkstra",
        name="Dijkstra 算法",
        category="graphs",
        difficulty="advanced",
        fn=dijkstra,
        params_model=GraphParams,
        filename="dijkstra.py",
        make_tracer=_graph_tracer(),
    ),
    "prim": AlgorithmSpec(
        slug="prim",
        name="Prim 算法",
        category="graphs",
        difficulty="advanced",
        fn=prim,
        params_model=GraphParams,
        filename="prim.py",
        make_tracer=_graph_tracer(),
    ),
    "kruskal": AlgorithmSpec(
        slug="kruskal",
        name="Kruskal 算法",
        category="graphs",
        difficulty="advanced",
        fn=kruskal,
        params_model=GraphParams,
        filename="kruskal.py",
        make_tracer=_graph_tracer(),
    ),
    "heap-sort": AlgorithmSpec(
        slug="heap-sort",
        name="堆排序",
        category="sorting",
        difficulty="intermediate",
        fn=heap_sort,
        params_model=ArrayParams,
        filename="heap_sort.py",
    ),
    "shell-sort": AlgorithmSpec(
        slug="shell-sort",
        name="希尔排序",
        category="sorting",
        difficulty="intermediate",
        fn=shell_sort,
        params_model=ArrayParams,
        filename="shell_sort.py",
    ),
    "counting-sort": AlgorithmSpec(
        slug="counting-sort",
        name="计数排序",
        category="sorting",
        difficulty="intermediate",
        fn=counting_sort,
        params_model=ArrayParams,
        filename="counting_sort.py",
    ),
    "linear-search": AlgorithmSpec(
        slug="linear-search",
        name="线性查找",
        category="searching",
        difficulty="beginner",
        fn=linear_search,
        params_model=BinarySearchParams,
        filename="linear_search.py",
    ),
    "topological-sort": AlgorithmSpec(
        slug="topological-sort",
        name="拓扑排序",
        category="graphs",
        difficulty="intermediate",
        fn=topological_sort,
        params_model=GraphParams,
        filename="topological_sort.py",
        make_tracer=_graph_tracer(directed=True),
    ),
    "bellman-ford": AlgorithmSpec(
        slug="bellman-ford",
        name="Bellman-Ford 算法",
        category="graphs",
        difficulty="advanced",
        fn=bellman_ford,
        params_model=GraphParams,
        filename="bellman_ford.py",
        make_tracer=_graph_tracer(),
    ),
    "knapsack": AlgorithmSpec(
        slug="knapsack",
        name="0/1 背包",
        category="dp",
        difficulty="intermediate",
        fn=knapsack,
        params_model=KnapsackParams,
        filename="knapsack.py",
        make_tracer=_matrix_tracer(),
    ),
    "lcs": AlgorithmSpec(
        slug="lcs",
        name="最长公共子序列",
        category="dp",
        difficulty="intermediate",
        fn=lcs,
        params_model=PairParams,
        filename="lcs.py",
        make_tracer=_matrix_tracer(),
    ),
    "edit-distance": AlgorithmSpec(
        slug="edit-distance",
        name="编辑距离",
        category="dp",
        difficulty="intermediate",
        fn=edit_distance,
        params_model=PairParams,
        filename="edit_distance.py",
        make_tracer=_matrix_tracer(),
    ),
    "lis": AlgorithmSpec(
        slug="lis",
        name="最长递增子序列",
        category="dp",
        difficulty="intermediate",
        fn=lis,
        params_model=ArrayParams,
        filename="lis.py",
        make_tracer=_matrix_tracer(),
    ),
    "matrix-chain": AlgorithmSpec(
        slug="matrix-chain",
        name="矩阵连乘",
        category="dp",
        difficulty="advanced",
        fn=matrix_chain,
        params_model=ArrayParams,
        filename="matrix_chain.py",
        make_tracer=_matrix_tracer(),
    ),
    "longest-palindrome": AlgorithmSpec(
        slug="longest-palindrome",
        name="最长回文子串",
        category="dp",
        difficulty="intermediate",
        fn=longest_palindrome,
        params_model=StringParams,
        filename="longest_palindrome.py",
        make_tracer=_matrix_tracer(),
    ),
    "kmp": AlgorithmSpec(
        slug="kmp",
        name="KMP 字符串匹配",
        category="strings",
        difficulty="advanced",
        fn=kmp,
        params_model=PairParams,
        filename="kmp.py",
        make_tracer=_matrix_tracer(),
    ),
    "rabin-karp": AlgorithmSpec(
        slug="rabin-karp",
        name="Rabin-Karp 字符串哈希",
        category="strings",
        difficulty="advanced",
        fn=rabin_karp,
        params_model=PairParams,
        filename="rabin_karp.py",
        make_tracer=_matrix_tracer(),
    ),
    "manacher": AlgorithmSpec(
        slug="manacher",
        name="Manacher 算法",
        category="strings",
        difficulty="advanced",
        fn=manacher,
        params_model=StringParams,
        filename="manacher.py",
        make_tracer=_matrix_tracer(),
    ),
    "permutations": AlgorithmSpec(
        slug="permutations",
        name="全排列",
        category="backtracking",
        difficulty="intermediate",
        fn=permutations,
        params_model=PermutationParams,
        filename="permutations.py",
    ),
    "n-queens": AlgorithmSpec(
        slug="n-queens",
        name="N 皇后",
        category="backtracking",
        difficulty="advanced",
        fn=n_queens,
        params_model=NQueensParams,
        filename="n_queens.py",
        make_tracer=_matrix_tracer(),
    ),
    "combination-sum": AlgorithmSpec(
        slug="combination-sum",
        name="组合总和",
        category="backtracking",
        difficulty="intermediate",
        fn=combination_sum,
        params_model=CombinationSumParams,
        filename="combination_sum.py",
        make_tracer=_matrix_tracer(),
    ),
    "activity-selection": AlgorithmSpec(
        slug="activity-selection",
        name="活动选择",
        category="greedy",
        difficulty="intermediate",
        fn=activity_selection,
        params_model=ActivityParams,
        filename="activity_selection.py",
        make_tracer=_matrix_tracer(),
    ),
    "huffman": AlgorithmSpec(
        slug="huffman",
        name="霍夫曼编码",
        category="greedy",
        difficulty="advanced",
        fn=huffman,
        params_model=ArrayParams,
        filename="huffman.py",
        make_tracer=_snapshot_tree_tracer(),
    ),
    "hash-table": AlgorithmSpec(
        slug="hash-table",
        name="哈希表（拉链法）",
        category="data-structures",
        difficulty="intermediate",
        fn=hash_table,
        params_model=ArrayParams,
        filename="hash_table.py",
        make_tracer=_matrix_tracer(),
    ),
    "avl-tree": AlgorithmSpec(
        slug="avl-tree",
        name="AVL 树",
        category="data-structures",
        difficulty="advanced",
        fn=avl_tree,
        params_model=UniqueSequenceParams,
        filename="avl_tree.py",
        make_tracer=_snapshot_tree_tracer(),
    ),
    "trie": AlgorithmSpec(
        slug="trie",
        name="字典树 Trie",
        category="data-structures",
        difficulty="intermediate",
        fn=trie,
        params_model=TrieParams,
        filename="trie.py",
        make_tracer=_snapshot_tree_tracer(),
    ),
    "segment-tree": AlgorithmSpec(
        slug="segment-tree",
        name="线段树",
        category="data-structures",
        difficulty="advanced",
        fn=segment_tree,
        params_model=ArrayParams,
        filename="segment_tree.py",
        make_tracer=_snapshot_tree_tracer(),
    ),
    "fenwick-tree": AlgorithmSpec(
        slug="fenwick-tree",
        name="树状数组",
        category="data-structures",
        difficulty="advanced",
        fn=fenwick,
        params_model=ArrayParams,
        filename="fenwick_tree.py",
        make_tracer=_matrix_tracer(),
    ),
    "union-find": AlgorithmSpec(
        slug="union-find",
        name="并查集",
        category="data-structures",
        difficulty="intermediate",
        fn=union_find,
        params_model=UnionFindParams,
        filename="union_find.py",
        make_tracer=_matrix_tracer(),
    ),
    "floyd-warshall": AlgorithmSpec(
        slug="floyd-warshall",
        name="Floyd-Warshall 算法",
        category="graphs",
        difficulty="advanced",
        fn=floyd_warshall,
        params_model=GraphParams,
        filename="floyd_warshall.py",
        make_tracer=_matrix_tracer(),
    ),
    "tarjan-scc": AlgorithmSpec(
        slug="tarjan-scc",
        name="Tarjan 强连通分量",
        category="graphs",
        difficulty="advanced",
        fn=tarjan_scc,
        params_model=GraphParams,
        filename="tarjan_scc.py",
        make_tracer=_graph_tracer(directed=True),
    ),
    "max-flow": AlgorithmSpec(
        slug="max-flow",
        name="最大流",
        category="graphs",
        difficulty="advanced",
        fn=max_flow,
        params_model=GraphParams,
        filename="max_flow.py",
        make_tracer=_graph_tracer(directed=True),
    ),
    "a-star": AlgorithmSpec(
        slug="a-star",
        name="A* 搜索",
        category="graphs",
        difficulty="advanced",
        fn=a_star,
        params_model=GraphParams,
        filename="a_star.py",
        make_tracer=_graph_tracer(),
    ),
    "bipartite-matching": AlgorithmSpec(
        slug="bipartite-matching",
        name="二分图最大匹配",
        category="graphs",
        difficulty="advanced",
        fn=bipartite_matching,
        params_model=GraphParams,
        filename="bipartite_matching.py",
        make_tracer=_graph_tracer(),
    ),
    "islands": AlgorithmSpec(
        slug="islands",
        name="岛屿数量",
        category="graphs",
        difficulty="intermediate",
        fn=islands,
        params_model=GridParams,
        filename="islands.py",
        make_tracer=_matrix_tracer(),
    ),
    "sliding-window-max": AlgorithmSpec(
        slug="sliding-window-max",
        name="滑动窗口最大值",
        category="array",
        difficulty="advanced",
        fn=sliding_window_max,
        params_model=ArrayWindowParams,
        filename="sliding_window_max.py",
        make_tracer=_matrix_tracer(),
    ),
    "longest-unique-substring": AlgorithmSpec(
        slug="longest-unique-substring",
        name="无重复字符的最长子串",
        category="array",
        difficulty="intermediate",
        fn=longest_unique_substring,
        params_model=StringParams,
        filename="longest_unique_substring.py",
        make_tracer=_matrix_tracer(),
    ),
    "max-subarray": AlgorithmSpec(
        slug="max-subarray",
        name="最大子数组和",
        category="array",
        difficulty="intermediate",
        fn=max_subarray,
        params_model=IntListParams,
        filename="max_subarray.py",
        make_tracer=_matrix_tracer(),
    ),
    "climbing-stairs": AlgorithmSpec(
        slug="climbing-stairs",
        name="爬楼梯",
        category="dp",
        difficulty="beginner",
        fn=climbing_stairs,
        params_model=StairParams,
        filename="climbing_stairs.py",
        make_tracer=_matrix_tracer(),
    ),
    "house-robber": AlgorithmSpec(
        slug="house-robber",
        name="打家劫舍",
        category="dp",
        difficulty="intermediate",
        fn=house_robber,
        params_model=ArrayParams,
        filename="house_robber.py",
        make_tracer=_matrix_tracer(),
    ),
    "coin-change": AlgorithmSpec(
        slug="coin-change",
        name="零钱兑换",
        category="dp",
        difficulty="intermediate",
        fn=coin_change,
        params_model=CoinChangeParams,
        filename="coin_change.py",
        make_tracer=_matrix_tracer(),
    ),
    "unique-paths": AlgorithmSpec(
        slug="unique-paths",
        name="不同路径",
        category="dp",
        difficulty="intermediate",
        fn=unique_paths,
        params_model=TwoIntsParams,
        filename="unique_paths.py",
        make_tracer=_matrix_tracer(),
    ),
    "subsets": AlgorithmSpec(
        slug="subsets",
        name="子集",
        category="backtracking",
        difficulty="intermediate",
        fn=subsets,
        params_model=UniqueSequenceParams,
        filename="subsets.py",
        make_tracer=_matrix_tracer(),
    ),
    "generate-parentheses": AlgorithmSpec(
        slug="generate-parentheses",
        name="括号生成",
        category="backtracking",
        difficulty="intermediate",
        fn=generate_parentheses,
        params_model=ParenthesesParams,
        filename="generate_parentheses.py",
        make_tracer=_matrix_tracer(),
    ),
    "lru-cache": AlgorithmSpec(
        slug="lru-cache",
        name="LRU 缓存",
        category="data-structures",
        difficulty="advanced",
        fn=lru_cache,
        params_model=LruParams,
        filename="lru_cache.py",
        make_tracer=_matrix_tracer(),
    ),
}


def get_spec(slug: str) -> AlgorithmSpec:
    spec = REGISTRY.get(slug)
    if spec is None:
        raise AlgorithmNotFound(
            f"没有这个算法：{slug}",
            hint="可用算法见 GET /api/v1/algorithms",
        )
    return spec


def list_specs() -> list[AlgorithmSpec]:
    return list(REGISTRY.values())
