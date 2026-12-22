"""LeetCode 高频题型：滑动窗口、网格、DP、回溯与 LRU。"""

from __future__ import annotations

from collections import OrderedDict, deque

from app.algorithms.expanded.params import (
    parse_array_window,
    parse_coin_change,
    parse_grid,
    parse_int_list,
    parse_lru,
    parse_parentheses_n,
    parse_single,
    parse_stair_n,
    parse_two_ints,
)
from app.algorithms.graphs import GraphTracer, parse_graph
from app.algorithms.matrix import MatrixTracer
from app.schemas.step import EventType, HighlightKind


def bipartite_matching(items, trace: GraphTracer, edges: str, start: str):
    nodes, edge_list = parse_graph(edges, directed=False)
    trace.setup(
        nodes,
        edge_list,
        start,
        description="二分图匹配：红蓝染色分出左右两侧，再找增广路",
        seed_start=False,
    )
    adjacency: dict[str, list[str]] = {node: [] for node in nodes}
    for source, target, _ in edge_list:
        adjacency[source].append(target)
        adjacency[target].append(source)

    color: dict[str, int] = {}
    for node in nodes:
        if node in color:
            continue
        color[node] = 0
        queue = deque([node])
        while queue:
            current = queue.popleft()
            for neighbor in adjacency[current]:
                if neighbor not in color:
                    color[neighbor] = 1 - color[current]
                    queue.append(neighbor)

    left = [node for node in nodes if color.get(node) == 0]
    right = {node for node in nodes if color.get(node) == 1}
    match_right: dict[str, str] = {}

    def augment(node: str, seen: set[str]) -> bool:
        for neighbor in adjacency[node]:
            if neighbor not in right or neighbor in seen:
                continue
            seen.add(neighbor)
            trace.inspect_edge(node, neighbor, description=f"尝试把 {node} 和 {neighbor} 匹配")
            if neighbor not in match_right or augment(match_right[neighbor], seen):
                match_right[neighbor] = node
                trace.set_tree(
                    [f"{left_node}-{right_node}" for right_node, left_node in sorted(match_right.items())],
                    description=f"当前匹配：{sorted(match_right.items())}",
                )
                return True
        return False

    for node in left:
        trace.set_frontier([node], description=f"从左侧节点 {node} 开始找增广路")
        augment(node, set())

    trace.finish(description=f"最大匹配 {len(match_right)} 条边")


def sliding_window_max(items, trace: MatrixTracer, text: str):
    values, window = parse_array_window(text)
    best_indices: list[int] = []
    queue: deque[int] = deque()

    trace.sync(
        [values, []],
        EventType.INIT,
        f"窗口大小 {window}，用单调队列保存窗口内的候选最大值",
        row_labels=["数组", "单调队列"],
    )

    for index, value in enumerate(values):
        while queue and values[queue[-1]] <= value:
            queue.pop()
        queue.append(index)
        if queue[0] <= index - window:
            queue.popleft()
        if index >= window - 1:
            best_indices.append(queue[0])
            trace.sync(
                [values, [values[item] for item in queue]],
                EventType.WRITE,
                f"窗口 [{index - window + 1},{index}]：最大值是 {values[queue[0]]}",
                highlights=[(0, item) for item in range(index - window + 1, index + 1)],
            )

    trace.sync(
        [values, [values[index] for index in best_indices]],
        EventType.DONE,
        f"每个窗口的最大值：{[values[index] for index in best_indices]}",
        row_labels=["数组", "窗口最大值"],
        kind=HighlightKind.SORTED,
    )


def longest_unique_substring(items, trace: MatrixTracer, text: str):
    value = parse_single(text)
    last: dict[str, int] = {}
    left = 0
    best_start, best_len = 0, 0

    trace.sync([list(value)], EventType.INIT, f"字符串 {value!r}，维护一个没有重复字符的窗口")

    for right, char in enumerate(value):
        if char in last and last[char] >= left:
            left = last[char] + 1
        last[char] = right
        if right - left + 1 > best_len:
            best_len = right - left + 1
            best_start = left
        trace.sync(
            [list(value)],
            EventType.WRITE,
            f"右端 {char}：窗口 {value[left:right + 1]!r}，长度 {right - left + 1}",
            highlights=[(0, index) for index in range(left, right + 1)],
        )

    trace.sync(
        [list(value)],
        EventType.DONE,
        f"最长无重复子串是 {value[best_start:best_start + best_len]!r}，长度 {best_len}",
        highlights=[(0, index) for index in range(best_start, best_start + best_len)],
        kind=HighlightKind.SORTED,
        value=best_len,
    )


def max_subarray(items, trace: MatrixTracer, text: str):
    values = parse_int_list(text)
    ending = [0] * len(values)
    current = values[0]
    best = values[0]

    trace.sync(
        [values, ending],
        EventType.INIT,
        "Kadane：每个位置记录「以它结尾的最大子数组和」",
        row_labels=["数组", "以当前位置结尾的最大和"],
    )

    for index, value in enumerate(values):
        if index == 0:
            current = value
        else:
            current = max(value, current + value)
        ending[index] = current
        best = max(best, current)
        trace.sync(
            [values, ending],
            EventType.WRITE,
            f"以 {value} 结尾的最大和是 {current}，全局最大 {best}",
            highlights=[(0, index), (1, index)],
        )

    trace.sync(
        [values, ending],
        EventType.DONE,
        f"最大子数组和是 {best}",
        kind=HighlightKind.SORTED,
        value=best,
    )


def climbing_stairs(items, trace: MatrixTracer, text: str):
    n = parse_stair_n(text)
    dp = [0] * (n + 1)
    dp[0] = dp[1] = 1

    trace.sync(
        [dp],
        EventType.INIT,
        f"爬到第 {n} 级：第 0 级和第 1 级各有 1 种走法",
        row_labels=["dp"],
        col_labels=[str(index) for index in range(n + 1)],
    )

    for index in range(2, n + 1):
        dp[index] = dp[index - 1] + dp[index - 2]
        trace.sync(
            [dp],
            EventType.WRITE,
            f"dp[{index}] = dp[{index - 1}] + dp[{index - 2}] = {dp[index]}",
            highlights=[(0, index)],
        )

    trace.sync(
        [dp],
        EventType.DONE,
        f"爬到第 {n} 级共有 {dp[n]} 种走法",
        highlights=[(0, n)],
        kind=HighlightKind.SORTED,
        value=dp[n],
    )


def house_robber(items, trace: MatrixTracer):
    values = list(items)
    n = len(values)
    dp = [0] * n

    trace.sync(
        [values, dp],
        EventType.INIT,
        "不能偷相邻的房子：dp[i] 是前 i 间房能偷到的最大金额",
        row_labels=["金额", "dp"],
    )

    for index, value in enumerate(values):
        if index == 0:
            dp[index] = value
        elif index == 1:
            dp[index] = max(values[0], value)
        else:
            dp[index] = max(dp[index - 1], dp[index - 2] + value)
        trace.sync(
            [values, dp],
            EventType.WRITE,
            f"到第 {index + 1} 间房：偷它的方案 {dp[index - 2] + value if index >= 2 else value}，最大 {dp[index]}",
            highlights=[(0, index), (1, index)],
        )

    trace.sync(
        [values, dp],
        EventType.DONE,
        f"最多能偷 {dp[-1]}",
        highlights=[(1, n - 1)],
        kind=HighlightKind.SORTED,
        value=dp[-1],
    )


def coin_change(items, trace: MatrixTracer, text: str):
    coins, amount = parse_coin_change(text)
    impossible = amount + 1
    dp = [impossible] * (amount + 1)
    dp[0] = 0

    trace.sync(
        [dp],
        EventType.INIT,
        f"硬币 {coins}，目标金额 {amount}；初始只有 0 金额需要 0 枚",
        row_labels=["dp"],
        col_labels=[str(index) for index in range(amount + 1)],
    )

    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total and dp[total - coin] + 1 < dp[total]:
                dp[total] = dp[total - coin] + 1
        trace.sync(
            [dp],
            EventType.WRITE,
            f"凑出 {total} 元最少需要 {dp[total] if dp[total] < impossible else '∞'} 枚硬币",
            highlights=[(0, total)],
        )

    answer = dp[amount] if dp[amount] < impossible else -1
    trace.sync(
        [dp],
        EventType.DONE,
        f"凑出 {amount} 元最少需要 {answer} 枚硬币",
        highlights=[(0, amount)],
        kind=HighlightKind.SORTED,
        value=answer,
    )


def unique_paths(items, trace: MatrixTracer, text: str):
    rows, cols = parse_two_ints(text)
    dp = [[0] * cols for _ in range(rows)]
    row_labels = [str(index + 1) for index in range(rows)]
    col_labels = [str(index + 1) for index in range(cols)]
    trace.sync(
        dp,
        EventType.INIT,
        f"{rows}×{cols} 网格，每一步只能向右或向下走",
        row_labels=row_labels,
        col_labels=col_labels,
    )
    for row in range(rows):
        for col in range(cols):
            if row == 0 or col == 0:
                dp[row][col] = 1
            else:
                dp[row][col] = dp[row - 1][col] + dp[row][col - 1]
            trace.sync(
                dp,
                EventType.WRITE,
                f"到达 ({row + 1},{col + 1}) 的路径数是 {dp[row][col]}",
                highlights=[(row, col)],
                row_labels=row_labels,
                col_labels=col_labels,
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"{rows}×{cols} 网格从左上到右下有 {dp[rows - 1][cols - 1]} 条路径",
        highlights=[(rows - 1, cols - 1)],
        kind=HighlightKind.SORTED,
        value=dp[rows - 1][cols - 1],
    )


def subsets(items, trace: MatrixTracer):
    values = list(items)
    path: list[int] = []

    trace.sync(
        [values, []],
        EventType.INIT,
        f"从 {values} 生成所有子集",
        row_labels=["候选", "当前子集"],
    )

    def backtrack(start: int) -> None:
        trace.sync(
            [values, list(path)],
            EventType.MARK_SORTED,
            f"记录子集 {path}",
            highlights=[(1, index) for index in range(len(path))],
            kind=HighlightKind.SORTED,
        )
        for index in range(start, len(values)):
            path.append(values[index])
            trace.sync(
                [values, list(path)],
                EventType.PUSH,
                f"选入 {values[index]}",
                highlights=[(0, index), (1, len(path) - 1)],
            )
            backtrack(index + 1)
            path.pop()

    backtrack(0)
    trace.sync([values, []], EventType.DONE, "所有子集枚举完毕")


def generate_parentheses(items, trace: MatrixTracer, text: str):
    n = parse_parentheses_n(text)
    prefix: list[str] = []

    trace.sync([[]], EventType.INIT, f"生成 {n} 对括号的所有合法组合", row_labels=["当前序列"])

    def backtrack(opened: int, closed: int) -> None:
        trace.sync(
            [list(prefix)],
            EventType.COMPARE,
            f"当前 {''.join(prefix) or '空'}（已放 {opened} 个左括号、{closed} 个右括号）",
        )
        if len(prefix) == 2 * n:
            trace.sync(
                [list(prefix)],
                EventType.MARK_SORTED,
                f"得到一个合法组合 {''.join(prefix)}",
                kind=HighlightKind.SORTED,
            )
            return
        if opened < n:
            prefix.append("(")
            backtrack(opened + 1, closed)
            prefix.pop()
        if closed < opened:
            prefix.append(")")
            backtrack(opened, closed + 1)
            prefix.pop()

    backtrack(0, 0)
    trace.sync([[]], EventType.DONE, f"{n} 对括号的组合生成完毕")


def islands(items, trace: MatrixTracer, text: str):
    grid = parse_grid(text)
    rows, cols = len(grid), len(grid[0])
    count = 0

    trace.sync(
        grid,
        EventType.INIT,
        f"{rows}×{cols} 网格，1 是陆地、0 是水",
        row_labels=[str(index) for index in range(rows)],
        col_labels=[str(index) for index in range(cols)],
    )

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] != "1":
                continue
            count += 1
            stack = [(row, col)]
            trace.sync(
                grid,
                EventType.SELECT,
                f"发现第 {count} 座岛，从 ({row},{col}) 开始搜索",
                highlights=[(row, col)],
                kind=HighlightKind.PIVOT,
            )
            while stack:
                current_row, current_col = stack.pop()
                if (
                    current_row < 0
                    or current_row >= rows
                    or current_col < 0
                    or current_col >= cols
                    or grid[current_row][current_col] != "1"
                ):
                    continue
                grid[current_row][current_col] = "2"
                trace.sync(
                    grid,
                    EventType.VISIT,
                    f"访问陆地 ({current_row},{current_col})，标记为已访问",
                    highlights=[(current_row, current_col)],
                )
                stack.extend(
                    [
                        (current_row + 1, current_col),
                        (current_row - 1, current_col),
                        (current_row, current_col + 1),
                        (current_row, current_col - 1),
                    ]
                )

    trace.sync(
        grid,
        EventType.DONE,
        f"一共找到 {count} 座岛",
        kind=HighlightKind.SORTED,
        value=count,
    )


def lru_cache(items, trace: MatrixTracer, text: str):
    capacity, accesses = parse_lru(text)
    cache: OrderedDict[int, int] = OrderedDict()
    hits = misses = 0

    trace.sync(
        [list(cache.keys())],
        EventType.INIT,
        f"容量 {capacity} 的 LRU 缓存，访问序列 {accesses}",
        row_labels=["最近使用 → 最久未用"],
    )

    for key in accesses:
        if key in cache:
            cache.move_to_end(key, last=False)
            hits += 1
            result = "命中"
        else:
            cache[key] = key
            cache.move_to_end(key, last=False)
            misses += 1
            result = "未命中"
            if len(cache) > capacity:
                cache.popitem(last=True)
        trace.sync(
            [list(cache.keys())],
            EventType.WRITE,
            f"访问 {key}：{result}，缓存 {list(cache.keys())}",
            highlights=[(0, 0)],
        )

    trace.sync(
        [list(cache.keys())],
        EventType.DONE,
        f"结束：命中 {hits} 次、未命中 {misses} 次",
        kind=HighlightKind.SORTED,
        value=hits,
    )
