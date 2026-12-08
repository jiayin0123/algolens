"""图论算法：BFS / DFS / Dijkstra。

三个算法共用同一套记录器，差别只在"待处理集合"的语义：
- BFS 用队列（先进先出）→ 一层一层扩散
- DFS 用栈（后进先出）→ 一条路走到底
- Dijkstra 用按距离排序的优先队列 → 每次取最近的

所以舞台上看到的"待处理集合并排、逐个点亮"是同一套机制，
只是取出的顺序不同——这正是理解它们区别的最直观方式。

约定：所有状态变更都通过 trace 的方法完成，**不允许直接改 trace.distances**。
否则状态变了却没有步骤，UI 上会出现无法解释的跳跃。
"""

from __future__ import annotations

from app.algorithms.graphs import GraphTracer, parse_graph


def prim(items, trace: GraphTracer, edges: str, start: str):
    """Prim：从一个点长起来，每次把"连接树内外的最便宜那条边"拉进来。"""
    nodes, edge_list = parse_graph(edges)
    trace.setup(nodes, edge_list, start, f"从 {start} 开始长树，每次挑连接树内外最便宜的边")

    in_tree = {start}
    trace.mark_visited(start, f"{start} 作为起点，先在树里")
    trace.set_component(start, start, f"初始树只有 {start}")
    total = 0.0

    while len(in_tree) < len(nodes):
        candidate = None
        for a, b, weight in edge_list:
            if a in in_tree and b in in_tree:
                continue
            if a not in in_tree and b not in in_tree:
                continue
            inner, outer = (a, b) if a in in_tree else (b, a)
            if candidate is None or weight < candidate[2]:
                candidate = (inner, outer, weight)

        if candidate is None:
            trace.finish(description="剩下的节点和树不连通，无法生成完整生成树")
            return

        inner, outer, weight = candidate
        trace.inspect_edge(inner, outer, f"连接树内外最便宜的边是 {inner}-{outer}（{weight:g}）")
        trace.add_tree_edge(inner, outer, weight, f"把 {outer} 拉进树，代价 {weight:g}")
        trace.set_parent(outer, inner, f"{outer} 是从 {inner} 连进来的")
        in_tree.add(outer)
        total += weight
        trace.mark_visited(outer, f"{outer} 加入生成树，当前总权重 {total:g}")

    trace.finish(description=f"最小生成树完成，共 {len(in_tree) - 1} 条边，总权重 {total:g}")


def kruskal(items, trace: GraphTracer, edges: str, start: str):
    """Kruskal：把边按权重从小到大排，能加就加，会成环就跳过。"""
    nodes, edge_list = parse_graph(edges)
    trace.setup(
        nodes,
        edge_list,
        start,
        "把所有边按权重从小到大排，逐条考虑：不成环就收，成环就跳过",
    )

    # 并查集：每个节点先自成一个分量
    parent = {nid: nid for nid in nodes}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]  # 路径压缩
            x = parent[x]
        return x

    ordered = sorted(edge_list, key=lambda e: e[2])
    total = 0.0
    picked = 0

    for a, b, weight in ordered:
        trace.inspect_edge(a, b, f"检查边 {a}-{b}，权重 {weight:g}")
        root_a, root_b = find(a), find(b)
        if root_a == root_b:
            trace.skip_edge(a, b, f"{a} 和 {b} 已经在同一个连通分量（{root_a}），加上会成环")
            continue

        trace.add_tree_edge(a, b, weight, f"{a} 和 {b} 分属不同分量，可以加入（{weight:g}）")
        parent[root_a] = root_b
        total += weight
        picked += 1
        for nid in nodes:
            trace.set_component(nid, find(nid))

        if picked == len(nodes) - 1:
            break

    trace.finish(description=f"最小生成树完成，共 {picked} 条边，总权重 {total:g}")


def _neighbours(edge_list, node_id: str) -> list[str]:
    """邻接表：无向图两边都算邻居。按边的声明顺序返回，结果稳定。"""
    result: list[str] = []
    for source, target, _ in edge_list:
        if source == node_id and target not in result:
            result.append(target)
        elif target == node_id and source not in result:
            result.append(source)
    return result


def _weight(edge_list, source: str, target: str) -> float:
    for a, b, weight in edge_list:
        if (a == source and b == target) or (a == target and b == source):
            return weight
    return 1.0


def _fmt(value: float | None) -> str:
    return "∞" if value is None else f"{value:g}"


def bfs(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges)
    trace.setup(nodes, edge_list, start, f"从 {start} 出发做广度优先搜索，用队列逐层扩散")

    order: list[str] = []
    while trace.frontier:
        current = trace.frontier[0]
        trace.pop_frontier(current, f"取出队首 {current}")
        order.append(current)

        for neighbour in _neighbours(edge_list, current):
            trace.inspect_edge(current, neighbour, f"看 {current} 的邻居 {neighbour}")
            if trace.status[neighbour] == "unvisited":
                depth = (trace.distances[current] or 0) + 1
                trace.set_parent(neighbour, current, f"{neighbour} 是从 {current} 走过来的")
                trace.update_distance(neighbour, depth, f"{neighbour} 在第 {depth:g} 层")
                trace.push_frontier(neighbour, f"{neighbour} 入队，等着被处理")

        trace.mark_visited(current, f"{current} 的邻居都处理完了")

    trace.finish(description=f"遍历顺序：{' → '.join(order)}")


def dfs(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges)
    trace.setup(nodes, edge_list, start, f"从 {start} 出发做深度优先搜索，用栈一条路走到底")

    order: list[str] = []
    while trace.frontier:
        current = trace.frontier[-1]
        trace.pop_frontier(current, f"取出栈顶 {current}")

        if trace.status.get(current) == "visited":
            continue
        order.append(current)

        for neighbour in reversed(_neighbours(edge_list, current)):
            if trace.status[neighbour] == "unvisited":
                trace.set_parent(neighbour, current, f"{neighbour} 是从 {current} 发现的")
                trace.push_frontier(neighbour, f"{neighbour} 压栈，下次优先走它")

        trace.mark_visited(current, f"{current} 处理完毕")

    trace.finish(description=f"遍历顺序：{' → '.join(order)}")


def dijkstra(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges)
    trace.setup(nodes, edge_list, start, f"从 {start} 出发求单源最短路径，每次取当前最近的节点")

    settled: list[str] = []
    while trace.frontier:
        # 优先队列：每次取距离最小的那个
        current = min(
            trace.frontier,
            key=lambda nid: (
                trace.distances[nid] if trace.distances[nid] is not None else float("inf")
            ),
        )
        trace.pop_frontier(
            current,
            f"挑出距离最小的 {current}（{_fmt(trace.distances[current])}），"
            f"它的最短距离就此确定",
        )
        settled.append(current)

        for neighbour in _neighbours(edge_list, current):
            if trace.status[neighbour] == "visited":
                continue
            weight = _weight(edge_list, current, neighbour)
            trace.inspect_edge(current, neighbour, f"看 {current} → {neighbour}，权重 {weight:g}")

            candidate = (trace.distances[current] or 0) + weight
            old = trace.distances[neighbour]
            if old is None or candidate < old:
                trace.set_parent(neighbour, current, f"{neighbour} 现在经 {current} 过来更近")
                trace.update_distance(
                    neighbour, candidate, f"{_fmt(old)} → {candidate:g}，更新 {neighbour} 的距离"
                )
                trace.push_frontier(neighbour, f"{neighbour} 入队，它的距离还有可能变小")

        trace.mark_visited(current, f"{current} 的距离 {_fmt(trace.distances[current])} 已确定")

    summary = "，".join(f"{nid}={_fmt(trace.distances[nid])}" for nid in settled)
    trace.finish(description=f"全部节点的最短距离：{summary}")