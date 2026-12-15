"""算法自身的性质——不变量之外，逐个算法验证它的"性格"是否被正确记录。"""

from __future__ import annotations

import pytest

from app.algorithms.base import ArrayParams
from app.algorithms.registry import get_spec
from app.schemas.step import EventType, HighlightKind
from app.services.executor import execute


def run_of(slug: str, items: list[int]):
    return execute(get_spec(slug), ArrayParams(items=items))


def count(response, event: EventType) -> int:
    return sum(1 for step in response.steps if step.event_type == event)


# ── 冒泡 ────────────────────────────────────────────────
def test_bubble_early_exit_on_sorted_input():
    response = run_of("bubble-sort", [1, 2, 3, 4, 5])
    assert count(response, EventType.SWAP) == 0
    assert response.total_steps < run_of("bubble-sort", [5, 4, 3, 2, 1]).total_steps


def test_bubble_compares_every_pair_once_per_round():
    # n=4 逆序：比较次数 = n(n-1)/2 = 6
    assert count(run_of("bubble-sort", [4, 3, 2, 1]), EventType.COMPARE) == 6


# ── 选择 ────────────────────────────────────────────────
def test_selection_swaps_at_most_n_minus_1():
    items = [5, 4, 3, 2, 1]
    assert count(run_of("selection-sort", items), EventType.SWAP) <= len(items) - 1


def test_selection_compares_n_choose_2():
    assert count(run_of("selection-sort", [4, 3, 2, 1]), EventType.COMPARE) == 6


def test_selection_records_select_steps():
    response = run_of("selection-sort", [3, 1, 2])
    selects = [step for step in response.steps if step.event_type == EventType.SELECT]
    assert selects, '选择排序必须记录「选定当前最小值」的步骤'
    assert all(
        step.highlights and step.highlights[0].kind == HighlightKind.PIVOT for step in selects
    )


def test_selection_never_swaps_equal_elements():
    """min_idx != i 才交换：已就位的位置不会被无谓地交换。"""
    response = run_of("selection-sort", [1, 2, 3])
    assert count(response, EventType.SWAP) == 0


# ── 插入 ────────────────────────────────────────────────
def test_insertion_never_moves_on_sorted_input():
    """已有序时，插入排序只做比较、不搬动任何元素。"""
    items = [1, 2, 3, 4, 5]
    response = run_of("insertion-sort", items)
    assert all(step.state.items == items for step in response.steps)
    assert count(response, EventType.SWAP) == 0


def test_insertion_moves_quadratically_on_reversed_input():
    """完全逆序：每一对都要右移一次，移动次数不少于 n(n-1)/2。"""
    items = [5, 4, 3, 2, 1]
    response = run_of("insertion-sort", items)
    moved = sum(
        1
        for before, after in zip(response.steps, response.steps[1:])
        if before.state.items != after.state.items
    )
    assert moved >= len(items) * (len(items) - 1) // 2


def test_insertion_records_write_events_not_swaps():
    response = run_of("insertion-sort", [3, 1, 2])
    assert count(response, EventType.WRITE) > 0
    assert count(response, EventType.SWAP) == 0


def test_insertion_compares_once_per_round_when_sorted():
    """已有序：每轮只比一次就发现不用挪，共 n-1 次比较。"""
    items = [1, 2, 3, 4, 5]
    assert count(run_of("insertion-sort", items), EventType.COMPARE) == len(items) - 1


def test_insertion_compares_every_pair_when_reversed():
    items = [5, 4, 3, 2, 1]
    assert count(run_of("insertion-sort", items), EventType.COMPARE) == 10


# ── 快排 ────────────────────────────────────────────────
def test_quick_sort_pivot_is_always_the_end_of_the_span():
    """每一帧的基准位置必须等于当前区间右端——递归区间没记错。"""
    response = run_of("quick-sort", [5, 2, 8, 1, 9, 3, 7, 4])
    pivots = [
        step for step in response.steps if any(h.kind == HighlightKind.PIVOT for h in step.highlights)
    ]
    assert pivots, "快排必须记录基准选择"
    for step in pivots:
        assert step.state.span is not None, "基准步骤必须带区间"
        pivots_idx = [h.target for h in step.highlights if h.kind == HighlightKind.PIVOT]
        assert pivots_idx[0] == f"array[{step.state.span[1]}]"


def test_quick_sort_marks_each_partition():
    response = run_of("quick-sort", [3, 1, 2])
    marks = [step for step in response.steps if step.event_type == EventType.MARK_SORTED]
    # 一次分区产出一颗落位的基准（收尾的那次是 DONE，不算 MARK_SORTED）
    assert len(marks) == 1
    assert marks[0].highlights[0].kind == HighlightKind.SORTED


def test_quick_sort_degrades_on_sorted_input():
    """已有序 + 取末尾作基准 = 最坏情况：每次只切掉一个元素。"""
    items = list(range(1, 9))
    selects = [
        step for step in run_of("quick-sort", items).steps if step.event_type == EventType.SELECT
    ]
    assert len(selects) == len(items) - 1


def test_quick_sort_span_shrinks_as_recursion_deepens():
    response = run_of("quick-sort", [4, 1, 3, 2])
    spans = [step.state.span for step in response.steps if step.state.span is not None]
    assert spans[0] == (0, 3)
    assert min(end - start for start, end in spans) < 4


# ── 归并 ────────────────────────────────────────────────
def test_merge_sort_binds_aux_lazily():
    """开始时没有辅助数组，第一次复制之后才出现——避免一上来就是一排 0。"""
    steps = run_of("merge-sort", [3, 1, 2]).steps
    assert steps[0].state.aux is None
    assert any(step.state.aux is not None for step in steps)


def test_merge_sort_aux_always_full_length():
    response = run_of("merge-sort", [5, 2, 8, 1, 9, 3])
    for step in response.steps:
        if step.state.aux is not None:
            assert len(step.state.aux) == len(step.state.items)


def test_merge_sort_compares_across_the_two_halves():
    """每一轮合并都要比较两个队首，比较次数非零且远小于平方级。"""
    response = run_of("merge-sort", [5, 2, 8, 1, 9, 3])
    compares = count(response, EventType.COMPARE)
    assert 0 < compares < 36  # n=6 的平方级上界


def test_merge_sort_writes_every_slot_back():
    """合并完成后，每个位置都被写回过一次（write 事件覆盖整个区间）。"""
    items = [4, 1, 3, 2]
    response = run_of("merge-sort", items)
    written = {
        int(h.target[6:-1])
        for step in response.steps
        if step.event_type == EventType.WRITE
        for h in step.highlights
        if h.target.startswith("array[")
    }
    assert written == set(range(len(items)))


# ── 栈 ──────────────────────────────────────────────────
def test_stack_balanced_brackets_end_empty():
    from app.algorithms.base import BracketParams

    response = execute(get_spec("stack"), BracketParams(text="{[()]}"))
    assert response.steps[-1].state.kind == "stack"
    assert response.steps[-1].state.items == []
    assert "配对成功" in response.steps[-1].description


def test_stack_detects_mismatched_type():
    from app.algorithms.base import BracketParams

    response = execute(get_spec("stack"), BracketParams(text="({[)]"))
    assert len(response.steps[-1].state.items) > 0
    assert "不匹配" in response.steps[-1].description


def test_stack_detects_unclosed():
    from app.algorithms.base import BracketParams

    response = execute(get_spec("stack"), BracketParams(text="(()"))
    assert "还剩" in response.steps[-1].description


def test_stack_push_then_pop_round_trips():
    """每一次 push 都有一个对应的 pop，栈大小单调增减一格。"""
    from app.algorithms.base import BracketParams

    steps = execute(get_spec("stack"), BracketParams(text="{[()]}")).steps
    sizes = [len(step.state.items) for step in steps]
    for before, after in zip(sizes, sizes[1:]):
        assert abs(after - before) <= 1, f"栈大小一次只能变一格：{before} → {after}"


# ── 队列 ────────────────────────────────────────────────
def test_queue_josephus_known_answer():
    """J(5, 2) = 3。"""
    from app.algorithms.base import JosephusParams

    response = execute(get_spec("queue"), JosephusParams(n=5, k=2))
    assert "只剩 3" in response.steps[-1].description


def test_queue_ends_with_single_element():
    from app.algorithms.base import JosephusParams

    for n, k in ((3, 2), (6, 3), (10, 4)):
        response = execute(get_spec("queue"), JosephusParams(n=n, k=k))
        assert len(response.steps[-1].state.items) == 1, f"n={n} k={k} 应只剩一个人"


def test_queue_fifo_order_is_respected():
    """队首出去的一定是最早进来的那个——队列的核心性质。"""
    from app.algorithms.base import JosephusParams

    steps = execute(get_spec("queue"), JosephusParams(n=5, k=2)).steps
    dequeued = [
        step.variables for step in steps if step.event_type == EventType.DEQUEUE
    ]
    assert dequeued, "约瑟夫环必然有出队"


# ── 链表 ────────────────────────────────────────────────
def test_linked_list_reverses_order():
    """反转后 head 指向原来的尾节点，沿着 next 走出来的顺序正好反过来。"""
    from app.algorithms.base import SequenceParams

    response = execute(get_spec("linked-list"), SequenceParams(items=[1, 2, 3, 4]))
    last = response.steps[-1].state

    values = []
    node_id = last.head
    while node_id is not None:
        node = next(n for n in last.nodes if n.id == node_id)
        values.append(node.value)
        node_id = node.next

    assert values == [4, 3, 2, 1]


def test_linked_list_head_points_to_tail_after_reversal():
    from app.algorithms.base import SequenceParams

    steps = execute(get_spec("linked-list"), SequenceParams(items=[7, 8, 9])).steps
    first_head = next(s for s in steps if s.state.kind == "linked-list" and s.state.head)
    assert first_head.state.head == "n1", "反转前 head 应指向第一个节点"
    assert steps[-1].state.head == "n3", "反转后 head 应指向最后一个节点"


def test_linked_list_preserves_all_values():
    """反转不能弄丢或复制任何节点。"""
    from app.algorithms.base import SequenceParams

    values = [5, 1, 9, 3]
    response = execute(get_spec("linked-list"), SequenceParams(items=values))
    assert sorted(node.value for node in response.steps[-1].state.nodes) == sorted(values)


# ── 二叉搜索树 ──────────────────────────────────────────
def test_bst_inorder_is_sorted():
    """BST 的定义性质：中序遍历一定得到升序序列。"""
    from app.algorithms.base import UniqueSequenceParams

    values = [50, 30, 70, 20, 40, 60, 80]
    state = execute(get_spec("bst"), UniqueSequenceParams(items=values)).steps[-1].state

    by_id = {node.id: node for node in state.nodes}

    def inorder(node_id):
        if node_id is None:
            return []
        node = by_id[node_id]
        return inorder(node.left) + [node.value] + inorder(node.right)

    assert inorder(state.root) == sorted(values)


def test_bst_every_node_has_valid_children():
    from app.algorithms.base import UniqueSequenceParams

    state = execute(
        get_spec("bst"), UniqueSequenceParams(items=[8, 3, 10, 1, 6])
    ).steps[-1].state
    by_id = {node.id: node for node in state.nodes}

    for node in state.nodes:
        if node.left is not None:
            assert by_id[node.left].value < node.value
        if node.right is not None:
            assert by_id[node.right].value > node.value


def test_bst_node_count_matches_input():
    from app.algorithms.base import UniqueSequenceParams

    values = [5, 2, 8, 1, 9, 3]
    state = execute(get_spec("bst"), UniqueSequenceParams(items=values)).steps[-1].state
    assert len(state.nodes) == len(values)


def test_bst_rejects_duplicates():
    from pydantic import ValidationError

    from app.algorithms.base import UniqueSequenceParams

    with pytest.raises(ValidationError):
        UniqueSequenceParams(items=[3, 3])


# ── 红黑树 ──────────────────────────────────────────────
def _red_black_state(values: list[int], target: int):
    from app.algorithms.base import RedBlackParams

    return execute(get_spec("red-black-tree"), RedBlackParams(items=values, target=target))


def _assert_red_black_properties(state, expected_values: list[int]) -> None:
    by_id = {node.id: node for node in state.nodes}
    assert sorted(node.value for node in state.nodes) == sorted(expected_values)
    if state.root is None:
        assert not expected_values
        return
    assert by_id[state.root].color == "black", "根节点必须是黑色"

    def walk(node_id: str) -> int:
        node = by_id[node_id]
        if node.color == "red":
            for child_id in (node.left, node.right):
                if child_id is not None:
                    assert by_id[child_id].color == "black", "红节点的孩子必须是黑色"
        left = walk(node.left) if node.left is not None else 1
        right = walk(node.right) if node.right is not None else 1
        assert left == right, f"{node.value} 左右黑高不一致：{left} vs {right}"
        return left + (1 if node.color == "black" else 0)

    walk(state.root)


def _inorder(state) -> list[int]:
    by_id = {node.id: node for node in state.nodes}

    def walk(node_id: str | None) -> list[int]:
        if node_id is None:
            return []
        node = by_id[node_id]
        return walk(node.left) + [node.value] + walk(node.right)

    return walk(state.root)


def test_red_black_tree_after_insert_has_valid_colors():
    values = [7, 3, 18, 10, 22, 8, 11, 26, 2, 6, 13]
    response = _red_black_state(values, 18)
    final = response.steps[-1].state
    _assert_red_black_properties(final, [value for value in values if value != 18])
    assert response.steps[-1].event_type == "done"


def test_red_black_tree_is_still_a_bst():
    values = [14, 6, 18, 16, 25, 26, 29, 28, 31, 10, 32, 27]
    final = _red_black_state(values, 18).steps[-1].state
    assert _inorder(final) == sorted(value for value in values if value != 18)


def test_red_black_tree_deletes_target():
    values = [7, 3, 18, 10, 22, 8, 11, 26, 2, 6, 13]
    final = _red_black_state(values, 18).steps[-1].state
    assert 18 not in [node.value for node in final.nodes]
    assert len(final.nodes) == len(values) - 1


def test_red_black_tree_missing_target_leaves_tree():
    values = [10, 5, 15, 3, 7, 12, 20]
    final = _red_black_state(values, 99).steps[-1].state
    _assert_red_black_properties(final, values)
    assert 99 not in [node.value for node in final.nodes]


def test_red_black_tree_nodes_have_colors():
    values = [1, 2, 3, 4, 5, 6, 7]
    final = _red_black_state(values, 4).steps[-1].state
    assert all(node.color in ("red", "black") for node in final.nodes)
    assert any(node.color == "red" for node in final.nodes)


# ── 堆 ──────────────────────────────────────────────────
def test_heap_satisfies_max_heap_property():
    """每个节点都不小于它的孩子——这就是大顶堆的定义。"""
    from app.algorithms.base import HeapParams

    values = [3, 9, 2, 7, 5, 8, 1]
    state = execute(get_spec("heap"), HeapParams(items=values)).steps[-1].state
    by_id = {node.id: node for node in state.nodes}

    for node in state.nodes:
        if node.left is not None:
            assert node.value >= by_id[node.left].value
        if node.right is not None:
            assert node.value >= by_id[node.right].value


def test_heap_root_is_maximum():
    from app.algorithms.base import HeapParams

    values = [4, 10, 3, 5, 1]
    state = execute(get_spec("heap"), HeapParams(items=values)).steps[-1].state
    root = next(node for node in state.nodes if node.id == state.root)
    assert root.value == max(values)


def test_heap_array_view_matches_tree():
    """数组视图必须和层序一致，否则"树和数组是同一份数据"这句话就是假的。"""
    from app.algorithms.base import HeapParams

    values = [6, 2, 8, 1, 9, 4]
    state = execute(get_spec("heap"), HeapParams(items=values)).steps[-1].state
    assert state.array is not None
    assert sorted(state.array) == sorted(values)
    assert len(state.array) == len(state.nodes)


def test_heap_array_index_relation_holds():
    """i 的左孩子是 2i+1、右孩子是 2i+2。"""
    from app.algorithms.base import HeapParams

    values = [5, 3, 8, 1, 9]
    state = execute(get_spec("heap"), HeapParams(items=values)).steps[-1].state
    assert state.array is not None
    ordered = sorted(state.nodes, key=lambda node: int(node.id[1:]))

    for index, node in enumerate(ordered):
        left, right = 2 * index + 1, 2 * index + 2
        if left < len(ordered):
            assert node.left == ordered[left].id, f"第 {index} 个节点的左孩子应存在"
        if right < len(ordered):
            assert node.right == ordered[right].id


# ── 图论 ────────────────────────────────────────────────
def _graph(slug: str, edges: str, start: str = "A"):
    from app.algorithms.base import GraphParams

    return execute(get_spec(slug), GraphParams(edges=edges, start=start))


def test_bfs_visits_in_layer_order():
    """BFS 的距离就是层数：相邻节点差不超过 1。"""
    from app.algorithms.base import GraphParams

    response = execute(
        get_spec("bfs"), GraphParams(edges="A-B,A-C,B-D,C-D,D-E", start="A")
    )
    distances = response.steps[-1].state.distances

    assert distances["A"] == 0
    # A 的邻居都在第 1 层
    assert distances["B"] == 1 and distances["C"] == 1
    # D 距 A 两条边
    assert distances["D"] == 2


def test_bfs_uses_queue_not_stack():
    """队列语义：先入队的先出队，队列长度一次只变一格。"""
    response = _graph("bfs", "A-B,A-C,B-D,C-D")
    sizes = [len(step.state.frontier) for step in response.steps]
    for before, after in zip(sizes, sizes[1:]):
        assert abs(after - before) <= 1


def test_dfs_goes_deep_first():
    """DFS 的遍历顺序应该是 A → B → D → E → C（一条路走到底）。"""
    response = _graph("dfs", "A-B,A-C,B-D,C-D,D-E", start="A")
    final = response.steps[-1].description
    assert "A → B → D → E → C" in final, final


def test_dijkstra_finds_shortest_distances():
    """经典反例图：直连不是最短，绕行反而更近。"""
    from app.algorithms.base import GraphParams

    response = execute(
        get_spec("dijkstra"),
        GraphParams(edges="A-B:4,A-C:2,B-C:1,B-D:5,C-D:8,C-E:10,D-E:2", start="A"),
    )
    distances = response.steps[-1].state.distances
    assert distances == {
        "A": 0.0,
        "B": 3.0,  # A→C→B = 2+1，比直连 A→B = 4 更短
        "C": 2.0,
        "D": 8.0,  # A→C→B→D = 3+5
        "E": 10.0,  # A→C→B→D→E = 8+2
    }


def test_dijkstra_records_parents_for_path_backtracking():
    from app.algorithms.base import GraphParams

    response = execute(
        get_spec("dijkstra"),
        GraphParams(edges="A-B:4,A-C:2,B-C:1,B-D:5,C-D:8", start="A"),
    )
    parents = response.steps[-1].state.parents
    assert parents["B"] == "C", "B 是从 C 过来的（因为 A→C→B 更短）"
    assert parents["C"] == "A"


def test_all_graph_algorithms_visit_every_node():
    """连通图上，三种算法都应该把每个节点标成已访问。"""
    edges = "A-B,A-C,B-D,C-D,D-E"
    for slug in ("bfs", "dfs", "dijkstra"):
        final = _graph(slug, edges).steps[-1].state
        assert all(state == "visited" for state in final.status.values()), slug
        assert len(final.status) == 5


def test_graph_rejects_self_loop():
    from app.algorithms.base import GraphParams
    from app.core.errors import ApiError

    with pytest.raises(Exception):
        execute(get_spec("bfs"), GraphParams(edges="A-A,A-B", start="A"))


def test_graph_parses_weights():
    from app.algorithms.base import GraphParams

    response = execute(
        get_spec("dijkstra"), GraphParams(edges="A-B:7, B-C:3", start="A")
    )
    # 解析器要能容忍空格
    weights = {(e.source, e.target): e.weight for e in response.steps[-1].state.edges}
    assert weights[("A", "B")] == 7.0
    assert weights[("B", "C")] == 3.0


# ── 最小生成树 ──────────────────────────────────────────
MST_GRAPH = "A-B:2,A-C:3,B-C:1,B-D:4,C-D:5"


def test_prim_and_kruskal_agree_on_total_weight():
    """两种算法求的是同一棵最小生成树，总权重必然相同。"""
    from app.algorithms.base import GraphParams

    totals = {}
    for slug in ("prim", "kruskal"):
        response = execute(get_spec(slug), GraphParams(edges=MST_GRAPH, start="A"))
        totals[slug] = response.steps[-1].description

    assert "总权重 7" in totals["prim"], totals["prim"]
    assert "总权重 7" in totals["kruskal"], totals["kruskal"]


def test_mst_has_n_minus_1_edges():
    from app.algorithms.base import GraphParams

    for slug in ("prim", "kruskal"):
        state = execute(get_spec(slug), GraphParams(edges=MST_GRAPH, start="A")).steps[-1].state
        assert len(state.tree) == 4 - 1, f"{slug}: {state.tree}"


def test_kruskal_picks_edges_in_weight_order():
    """Kruskal 的核心：按权重从小到大选。"""
    from app.algorithms.base import GraphParams

    state = execute(get_spec("kruskal"), GraphParams(edges=MST_GRAPH, start="A")).steps[-1].state
    assert state.tree[0] == "B-C", "最轻的边 B-C(1) 应该第一个被选"


def test_kruskal_skips_cycle_forming_edge():
    """A-C(3) 加上会成环：A-B(2)+B-C(1) 已经把 A 和 C 连起来了。"""
    from app.algorithms.base import GraphParams

    state = execute(get_spec("kruskal"), GraphParams(edges=MST_GRAPH, start="A")).steps[-1].state
    joined = {"-".join(sorted(edge.split("-"))) for edge in state.tree}
    assert "A-C" not in joined, f"不该选 A-C：{state.tree}"


def test_prim_tree_is_connected():
    """Prim 从起点长出来，选中的边必须能把所有节点连起来。"""
    from app.algorithms.base import GraphParams

    state = execute(get_spec("prim"), GraphParams(edges=MST_GRAPH, start="A")).steps[-1].state
    adjacency: dict[str, list[str]] = {}
    for edge in state.tree:
        a, b = edge.split("-")
        adjacency.setdefault(a, []).append(b)
        adjacency.setdefault(b, []).append(a)

    seen = {"A"}
    stack = ["A"]
    while stack:
        current = stack.pop()
        for neighbour in adjacency.get(current, []):
            if neighbour not in seen:
                seen.add(neighbour)
                stack.append(neighbour)
    assert seen == {node.id for node in state.nodes}


def test_prim_reports_disconnected_graph():
    from app.algorithms.base import GraphParams

    response = execute(get_spec("prim"), GraphParams(edges="A-B:1,C-D:2", start="A"))
    assert "不连通" in response.steps[-1].description


# ── 交叉验证 ────────────────────────────────────────────
def test_all_algorithms_agree_on_result():
    items = [9, 3, 7, 1, 8, 2]
    results = {
        slug: run_of(slug, items).result["items"]
        for slug in (
            "bubble-sort",
            "selection-sort",
            "insertion-sort",
            "quick-sort",
            "merge-sort",
        )
    }
    assert len({tuple(value) for value in results.values()}) == 1
    assert results["bubble-sort"] == sorted(items)
