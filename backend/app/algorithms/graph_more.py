"""拓扑排序（Kahn 算法）与 Bellman-Ford。

两者都复用图的基本形态，但各有一个新看点：
- 拓扑排序：有向图 + 入度归零的顺序 → 输出序列本身就是答案
- Bellman-Ford：允许负权边，靠"反复松弛 V-1 轮"绕开 Dijkstra 的限制
"""

from __future__ import annotations

from app.algorithms.graphs import GraphTracer, parse_graph


def topological_sort(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=True)
    trace.setup(
        nodes,
        edge_list,
        start,
        "有向图：反复取出入度为 0 的节点，取完一个就把它指向的节点入度减一",
        seed_start=False,
    )

    indegree = {node: 0 for node in nodes}
    for _, target, _ in edge_list:
        indegree[target] += 1

    for node in nodes:
        trace.set_component(node, node, f"{node} 的入度是 {indegree[node]}")

    queue = [node for node in nodes if indegree[node] == 0]
    for node in queue:
        trace.push_frontier(node, f"{node} 入度为 0，可以直接取")

    order: list[str] = []
    while queue:
        current = queue.pop(0)
        trace.pop_frontier(current, f"取出 {current}，它现在可以排进序列了")
        order.append(current)
        trace.set_path(order, f"当前序列：{' → '.join(order)}")

        for source, target, _ in edge_list:
            if source != current:
                continue
            trace.inspect_edge(source, target, f"{current} 被取走了，{target} 的入度要减一")
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
                trace.push_frontier(target, f"{target} 入度归零，可以排队了")

        trace.mark_visited(current, f"{current} 已输出")

    if len(order) < len(nodes):
        missing = [node for node in nodes if node not in order]
        trace.finish(
            description=f"图里有环：{'、'.join(missing)} 的入度永远降不到 0，无法拓扑排序",
        )
    else:
        trace.finish(
            path=order,
            description=f"拓扑序：{' → '.join(order)}",
        )


def bellman_ford(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, allow_negative=True)
    trace.setup(
        nodes,
        edge_list,
        start,
        f"从 {start} 出发，把所有边松弛 {len(nodes) - 1} 轮——这是 Dijkstra 处理不了负权边的替代方案",
    )

    settled: list[str] = []
    for round_index in range(len(nodes) - 1):
        changed = False
        for source, target, weight in edge_list:
            if trace.distances[source] is None:
                continue
            trace.inspect_edge(
                source, target, f"第 {round_index + 1} 轮：看 {source} → {target}，权重 {weight:g}"
            )
            candidate = (trace.distances[source] or 0) + weight
            old = trace.distances[target]
            if old is None or candidate < old:
                trace.set_parent(target, source, f"{target} 目前经 {source} 过来更短")
                trace.update_distance(
                    target, candidate, f"{target} 的距离更新为 {candidate:g}"
                )
                changed = True

        if not changed:
            trace.mark_visited(start, f"第 {round_index + 1} 轮没有任何更新，可以提前结束")
            break

    for node in nodes:
        if node not in settled:
            trace.mark_visited(node, f"{node} 的最短距离已确定")

    summary = "，".join(
        f"{node}={('∞' if trace.distances[node] is None else f'{trace.distances[node]:g}')}"
        for node in nodes
    )
    trace.finish(description=f"全部节点的最短距离：{summary}")