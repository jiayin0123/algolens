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
    RedBlackParams,
    SequenceParams,
    Tracer,
    UniqueSequenceParams,
)
from app.algorithms.graph_algorithms import bfs, dfs, dijkstra, kruskal, prim
from app.algorithms.graph_more import bellman_ford, topological_sort
from app.algorithms.graphs import GraphTracer
from app.algorithms.linear import QueueTracer, StackTracer
from app.algorithms.nodes import LinkedListTracer, TreeTracer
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
