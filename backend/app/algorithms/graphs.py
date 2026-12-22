"""图论算法（BFS / DFS / Dijkstra）的记录器。

图的 state 和前面所有形态都不同：它同时要表达
- 节点状态（未访问 / 已发现 / 已访问 / 当前）
- 边的权重
- 距离表
- 待处理集合（队列 / 栈 / 优先队列）
- 回溯路径

所以 GraphTracer 的每一步都会把这五样一起快照下来。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from app.algorithms.trace_core import TraceCore, TraceInvariantError
from app.schemas.step import (
    EventType,
    GraphEdge,
    GraphNode,
    GraphState,
    Highlight,
    HighlightKind,
)


class GraphTracer(TraceCore):
    def __init__(
        self,
        fn: Callable[..., Any],
        max_steps: int = 2000,
        directed: bool = False,
    ) -> None:
        super().__init__(fn, max_steps)
        self.nodes: list[GraphNode] = []
        self.edges: list[GraphEdge] = []
        self.directed = directed
        self.status: dict[str, str] = {}
        self.distances: dict[str, float | None] = {}
        self.parents: dict[str, str | None] = {}
        self.frontier: list[str] = []
        self.path: list[str] = []
        self.tree: list[str] = []

    def _state(self) -> GraphState:
        return GraphState(
            nodes=[node.model_copy() for node in self.nodes],
            edges=[edge.model_copy() for edge in self.edges],
            directed=self.directed,
            status=dict(self.status),
            distances=dict(self.distances),
            parents=dict(self.parents),
            frontier=list(self.frontier),
            path=list(self.path),
            tree=list(self.tree),
        )

    # ── 建图 ────────────────────────────────────────────────
    def setup(
        self,
        node_ids: list[str],
        edges: list[tuple[str, str, float | None]],
        start: str,
        description: str | None = None,
        seed_start: bool = True,
        track_flow: bool = False,
    ) -> None:
        """建立图：节点、边、初始状态一次性给定。

        seed_start：是否把 start 预置进待处理集合。
        BFS/DFS/Dijkstra 需要（从起点出发）；拓扑排序不需要——
        它的队列应该是「所有入度为 0 的节点」，起点只是其中之一。
        """
        self.nodes = [GraphNode(id=nid, label=nid) for nid in node_ids]
        self.edges = [
            GraphEdge(
                source=src,
                target=dst,
                weight=weight,
                flow=0.0 if track_flow else None,
            )
            for src, dst, weight in edges
        ]
        for nid in node_ids:
            self.status[nid] = "unvisited"
            self.distances[nid] = None
            self.parents[nid] = None
        if seed_start:
            self.status[start] = "frontier"
            self.distances[start] = 0
            self.frontier = [start]

        self._emit(
            EventType.INIT,
            self._here(),
            description
            or f"图有 {len(node_ids)} 个节点、{len(edges)} 条边，从 {start} 出发",
            [Highlight(target=f"node:{start}", kind=HighlightKind.PIVOT)],
            {"start": start, "nodes": len(node_ids), "edges": len(edges)},
        )

    # ── 待处理集合 ──────────────────────────────────────────
    def push_frontier(
        self, node_id: str, description: str | None = None, **variables: Any
    ) -> None:
        if node_id in self.frontier:
            return
        self.frontier.append(node_id)
        self.status[node_id] = "frontier"
        self._emit(
            EventType.ENQUEUE,
            self._here(),
            description or f"{node_id} 加入待处理集合",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.ACTIVE)],
            dict(variables),
        )

    def pop_frontier(
        self, node_id: str, description: str | None = None, **variables: Any
    ) -> None:
        if node_id in self.frontier:
            self.frontier.remove(node_id)
        self.status[node_id] = "current"
        self._emit(
            EventType.DEQUEUE,
            self._here(),
            description or f"从待处理集合取出 {node_id}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.SWAP)],
            dict(variables),
        )

    def set_frontier(
        self,
        order: list[str],
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """直接重排待处理集合（A* 的优先队列需要按 f 值排序）。"""
        self.frontier = list(order)
        for node_id in self.frontier:
            if self.status.get(node_id) != "visited":
                self.status[node_id] = "frontier"
        self._emit(
            EventType.SELECT,
            self._here(),
            description or f"待处理集合：{', '.join(self.frontier) or '空'}",
            [],
            dict(variables),
        )

    def mark_visited(
        self, node_id: str, description: str | None = None, **variables: Any
    ) -> None:
        self.status[node_id] = "visited"
        self._emit(
            EventType.VISIT,
            self._here(),
            description or f"{node_id} 处理完毕，标记为已访问",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.SORTED)],
            dict(variables),
        )

    # ── 边与距离 ────────────────────────────────────────────
    def inspect_edge(
        self,
        source: str,
        target: str,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """看一眼这条边能不能带来更好的路径。"""
        weight = self._weight(source, target)
        suffix = f"，权重 {weight:g}" if weight is not None else ""
        self._emit(
            EventType.COMPARE,
            self._here(),
            description or f"检查边 {source} → {target}{suffix}",
            [
                Highlight(target=f"node:{source}", kind=HighlightKind.COMPARE),
                Highlight(target=f"node:{target}", kind=HighlightKind.COMPARE),
                Highlight(target=f"edge:{source}-{target}", kind=HighlightKind.COMPARE),
            ],
            dict(variables),
        )

    def update_distance(
        self,
        node_id: str,
        value: float,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        old = self.distances.get(node_id)
        self.distances[node_id] = value
        old_text = "∞" if old is None else f"{old:g}"
        self._emit(
            EventType.WRITE,
            self._here(),
            description or f"{node_id} 的距离从 {old_text} 更新为 {value:g}",
            [Highlight(target=f"node:{node_id}", kind=HighlightKind.ACTIVE)],
            {"value": value} | variables,
        )

    def set_parent(
        self, node_id: str, parent: str, description: str | None = None
    ) -> None:
        self.parents[node_id] = parent
        self._emit(
            EventType.WRITE,
            self._here(),
            description or f"记下 {node_id} 是从 {parent} 过来的",
            [],
            {},
        )

    def set_flow(
        self,
        source: str,
        target: str,
        flow: float,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """把一条边的当前流量记下来（最大流算法用）。"""
        for edge in self.edges:
            if edge.source == source and edge.target == target:
                edge.flow = flow
                break
            if not self.directed and edge.source == target and edge.target == source:
                edge.flow = flow
                break
        self._emit(
            EventType.WRITE,
            self._here(),
            description or f"边 {source}-{target} 的流量更新为 {flow:g}",
            [Highlight(target=f"edge:{source}-{target}", kind=HighlightKind.ACTIVE)],
            {"flow": flow} | variables,
        )

    def _weight(self, source: str, target: str) -> float | None:
        for edge in self.edges:
            if edge.source == source and edge.target == target:
                return edge.weight
            if not self.directed and edge.source == target and edge.target == source:
                return edge.weight
        return None

    # ── 最小生成树（Prim / Kruskal）──────────────────────────
    def add_tree_edge(
        self,
        source: str,
        target: str,
        weight: float,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """把一条边收进最小生成树。"""
        self.tree.append(f"{source}-{target}")
        self._emit(
            EventType.WRITE,
            self._here(),
            description or f"选中 {source}-{target}（权重 {weight:g}），加入生成树",
            [
                Highlight(target=f"edge:{source}-{target}", kind=HighlightKind.PATH),
                Highlight(target=f"node:{source}", kind=HighlightKind.SORTED),
                Highlight(target=f"node:{target}", kind=HighlightKind.SORTED),
            ],
            {"weight": weight} | variables,
        )

    def skip_edge(
        self,
        source: str,
        target: str,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """这条边会成环，丢弃。"""
        self._emit(
            EventType.MARK_SORTED,
            self._here(),
            description or f"{source}-{target} 会让树成环，跳过",
            [Highlight(target=f"edge:{source}-{target}", kind=HighlightKind.MUTED)],
            dict(variables),
        )

    def set_tree(
        self,
        edges: list[str],
        description: str | None = None,
        **variables: Any,
    ) -> None:
        """直接替换当前高亮的边集合（二分图匹配会整体更新匹配边）。"""
        self.tree = list(edges)
        self._emit(
            EventType.WRITE,
            self._here(),
            description or f"当前选中的边：{', '.join(self.tree) or '无'}",
            [Highlight(target=f"edge:{edge}", kind=HighlightKind.PATH) for edge in self.tree],
            dict(variables),
        )

    def set_component(
        self, node_id: str, root: str, description: str | None = None
    ) -> None:
        """并查集：记下这个节点当前的代表元。"""
        self.parents[node_id] = root
        self._emit(
            EventType.VISIT,
            self._here(),
            description or f"{node_id} 属于以 {root} 为代表的连通分量",
            [],
            {},
        )

    def set_path(
        self, order: list[str], description: str | None = None
    ) -> None:
        """记录"已确定的顺序"——拓扑排序用它累积输出序列。"""
        self.path = list(order)
        self._emit(
            EventType.VISIT,
            self._here(),
            description or f"当前已确定的顺序：{' → '.join(order)}",
            [Highlight(target=f"node:{nid}", kind=HighlightKind.SORTED) for nid in order],
            {},
        )

    # ── 收尾 ────────────────────────────────────────────────
    def finish(
        self,
        path: list[str] | None = None,
        description: str | None = None,
        **variables: Any,
    ) -> None:
        if path:
            self.path = list(path)
        for nid, state in self.status.items():
            if state != "unvisited":
                self.status[nid] = "visited"
        self._emit(
            EventType.DONE,
            self._here(),
            description or "遍历结束",
            [Highlight(target=f"node:{nid}", kind=HighlightKind.SORTED) for nid in self.path],
            dict(variables),
        )


def parse_graph(
    edges_text: str, directed: bool = False, allow_negative: bool = False
) -> tuple[list[str], list[tuple[str, str, float]]]:
    """把 "A-B:4, A-C B-D:7" 这样的边表解析成节点与带权边。

    支持的写法：
        A-B          无权重
        A-B:4        权重 4
        多个之间用逗号、分号或换行分隔
    """
    nodes: list[str] = []
    edges: list[tuple[str, str, float]] = []

    def touch(node_id: str) -> None:
        if node_id not in nodes:
            nodes.append(node_id)

    for raw in edges_text.replace(";", ",").replace("\n", ",").split(","):
        token = raw.strip()
        if not token:
            continue

        weight = 1.0
        if ":" in token:
            token, _, weight_text = token.partition(":")
            try:
                weight = float(weight_text.strip())
            except ValueError as exc:
                raise TraceInvariantError(f"权重不是数字：{weight_text!r}") from exc
            if weight <= 0 and not allow_negative:
                raise TraceInvariantError(f"权重必须为正数：{weight}")

        if "-" not in token:
            raise TraceInvariantError(f"边缺少 '-'：{token!r}")
        left, _, right = token.partition("-")
        source, target = left.strip(), right.strip()
        if not source or not target:
            raise TraceInvariantError(f"边的两端不能为空：{token!r}")
        if source == target:
            raise TraceInvariantError(f"不允许自环：{source}")
        if directed and any(e[0] == target and e[1] == source for e in edges):
            raise TraceInvariantError(f"有向图不能同时有两条反向边：{source}-{target}")

        touch(source)
        touch(target)
        edges.append((source, target, weight))

    if not edges:
        raise TraceInvariantError("至少要有一条边")
    return nodes, edges
