"""第二批图论算法：Floyd-Warshall、Tarjan、最大流、A*。"""

from __future__ import annotations

from collections import deque
import heapq

from app.algorithms.graphs import GraphTracer, parse_graph
from app.algorithms.matrix import MatrixTracer
from app.schemas.step import EventType, HighlightKind

INF = 10**9


def floyd_warshall(items, trace: MatrixTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=False)
    n = len(nodes)
    index = {node: idx for idx, node in enumerate(nodes)}
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for source, target, weight in edge_list:
        u, v = index[source], index[target]
        if weight < dist[u][v]:
            dist[u][v] = dist[v][u] = weight

    def display() -> list[list[int | str]]:
        return [[value if value < INF else "∞" for value in row] for row in dist]

    trace.sync(
        display(),
        EventType.INIT,
        f"初始化距离矩阵：对角 0，无边为 ∞；从 {start} 出发的图",
        row_labels=nodes,
        col_labels=nodes,
    )

    for k in range(n):
        for i in range(n):
            for j in range(n):
                candidate = dist[i][k] + dist[k][j]
                if candidate < dist[i][j]:
                    dist[i][j] = candidate
                    trace.sync(
                        display(),
                        EventType.WRITE,
                        f"经过 {nodes[k]}：{nodes[i]}→{nodes[j]} 更短，变成 {candidate}",
                        highlights=[(i, j)],
                    )

    trace.sync(
        display(),
        EventType.DONE,
        "所有点对之间的最短距离都算完了",
        kind=HighlightKind.SORTED,
    )


def tarjan_scc(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=True)
    trace.setup(
        nodes,
        edge_list,
        start,
        description=f"有向图，从 {start} 开始找强连通分量",
        seed_start=False,
    )
    adjacency = {node: [] for node in nodes}
    for source, target, _ in edge_list:
        adjacency[source].append(target)

    discovery: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    counter = 0
    components: list[list[str]] = []
    order = [start] + [node for node in nodes if node != start] if start in nodes else nodes

    def strongconnect(node: str) -> None:
        nonlocal counter
        counter += 1
        discovery[node] = low[node] = counter
        trace.update_distance(
            node,
            low[node],
            description=f"进入 {node}：disc={counter}，low={low[node]}",
            disc=counter,
            low=low[node],
        )
        trace.push_frontier(node, description=f"把 {node} 压入当前 DFS 栈")
        stack.append(node)
        on_stack.add(node)

        for neighbor in adjacency[node]:
            trace.inspect_edge(node, neighbor, description=f"检查边 {node}→{neighbor}")
            if neighbor not in discovery:
                trace.set_parent(neighbor, node, description=f"{neighbor} 由 {node} 首次发现")
                strongconnect(neighbor)
                low[node] = min(low[node], low[neighbor])
                trace.update_distance(
                    node,
                    low[node],
                    description=f"从 {neighbor} 返回：{node} 的 low 更新为 {low[node]}",
                    low=low[node],
                )
            elif neighbor in on_stack:
                low[node] = min(low[node], discovery[neighbor])
                trace.update_distance(
                    node,
                    low[node],
                    description=f"{neighbor} 还在栈上：{node} 的 low 可以取 {low[node]}",
                    low=low[node],
                )

        if low[node] == discovery[node]:
            component: list[str] = []
            while True:
                popped = stack.pop()
                on_stack.remove(popped)
                component.append(popped)
                trace.pop_frontier(popped, description=f"{popped} 出栈")
                trace.mark_visited(popped, description=f"{popped} 属于强连通分量 {component}")
                if popped == node:
                    break
            components.append(component)
            trace.set_path(component, description=f"发现强连通分量 {component}")

    for node in order:
        if node not in discovery:
            strongconnect(node)
    trace.finish(description=f"共发现 {len(components)} 个强连通分量")


def max_flow(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=True)
    source = start if start in nodes else nodes[0]
    sink = nodes[-1] if nodes[-1] != source else nodes[0]
    trace.setup(
        nodes,
        edge_list,
        source,
        description=f"源点 {source}，汇点 {sink}（节点列表最后一个节点）",
        seed_start=False,
        track_flow=True,
    )
    n = len(nodes)
    index = {node: idx for idx, node in enumerate(nodes)}
    capacity = [[0.0] * n for _ in range(n)]
    for u, v, weight in edge_list:
        capacity[index[u]][index[v]] += weight
    flow = [[0.0] * n for _ in range(n)]
    source_index, sink_index = index[source], index[sink]
    total = 0.0

    while True:
        parent = [-1] * n
        parent[source_index] = source_index
        queue = deque([source_index])
        while queue and parent[sink_index] == -1:
            current = queue.popleft()
            for neighbor in range(n):
                if (
                    parent[neighbor] == -1
                    and capacity[current][neighbor] - flow[current][neighbor] > 0
                ):
                    parent[neighbor] = current
                    queue.append(neighbor)
        if parent[sink_index] == -1:
            break

        bottleneck = float("inf")
        cursor = sink_index
        while cursor != source_index:
            previous = parent[cursor]
            bottleneck = min(
                bottleneck,
                capacity[previous][cursor] - flow[previous][cursor],
            )
            cursor = previous

        cursor = sink_index
        while cursor != source_index:
            previous = parent[cursor]
            flow[previous][cursor] += bottleneck
            flow[cursor][previous] -= bottleneck
            if capacity[previous][cursor] > 0:
                edge_source, edge_target = previous, cursor
                edge_flow = flow[previous][cursor]
            else:
                edge_source, edge_target = cursor, previous
                edge_flow = flow[cursor][previous]
            trace.set_flow(
                nodes[edge_source],
                nodes[edge_target],
                edge_flow,
                description=f"沿增广路：{nodes[edge_source]}→{nodes[edge_target]} 当前流量 {edge_flow:g}",
            )
            cursor = previous
        total += bottleneck

    trace.finish(description=f"最大流是 {total:g}")


def a_star(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=False)
    goal = nodes[-1]
    source = start if start in nodes else nodes[0]
    trace.setup(
        nodes,
        edge_list,
        source,
        description=f"从 {source} 到 {goal}，h 是到目标的边数",
        seed_start=False,
    )
    adjacency: dict[str, list[tuple[str, float]]] = {node: [] for node in nodes}
    for u, v, weight in edge_list:
        adjacency[u].append((v, weight))
        adjacency[v].append((u, weight))

    hop: dict[str, int | None] = {node: None for node in nodes}
    hop[goal] = 0
    queue = deque([goal])
    while queue:
        current = queue.popleft()
        for neighbor, _ in adjacency[current]:
            if hop[neighbor] is None:
                hop[neighbor] = (hop[current] or 0) + 1
                queue.append(neighbor)

    def heuristic(node: str) -> int:
        value = hop[node]
        return value if value is not None else 0

    distance: dict[str, float] = {node: float("inf") for node in nodes}
    distance[source] = 0.0
    parent: dict[str, str | None] = {node: None for node in nodes}
    open_heap: list[tuple[float, float, str]] = [(heuristic(source), 0.0, source)]
    closed: set[str] = set()
    trace.set_frontier([source], description=f"起点 {source}：g=0，h={heuristic(source)}")

    while open_heap:
        _, _, node = heapq.heappop(open_heap)
        if node in closed:
            continue
        if node == goal:
            break
        closed.add(node)
        trace.pop_frontier(node, description=f"取出 f 最小的 {node}")
        trace.mark_visited(node, description=f"{node} 已确定最短距离 {distance[node]:g}")
        for neighbor, weight in adjacency[node]:
            if neighbor in closed:
                continue
            trace.inspect_edge(
                node,
                neighbor,
                description=f"检查 {node}→{neighbor}，权重 {weight:g}",
            )
            tentative = distance[node] + weight
            if tentative < distance[neighbor]:
                distance[neighbor] = tentative
                parent[neighbor] = node
                trace.update_distance(
                    neighbor,
                    tentative,
                    description=f"{neighbor} 的 g 更新为 {tentative:g}",
                    g=tentative,
                    h=heuristic(neighbor),
                )
                heapq.heappush(
                    open_heap,
                    (tentative + heuristic(neighbor), tentative, neighbor),
                )
        frontier = [item[2] for item in sorted(open_heap) if item[2] not in closed]
        trace.set_frontier(
            frontier,
            description=f"待处理集合按 f=g+h 排序：{frontier}",
        )

    if distance[goal] == float("inf"):
        trace.finish(description="目标不可达")
    else:
        path: list[str] = []
        cursor: str | None = goal
        while cursor is not None:
            path.append(cursor)
            cursor = parent[cursor]
        path.reverse()
        trace.finish(
            path=path,
            description=f"最短路：{' → '.join(path)}，总权重 {distance[goal]:g}",
        )
