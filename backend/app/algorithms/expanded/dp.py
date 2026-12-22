"""动态规划：用二维表把「状态 → 转移」一格格画出来。"""

from __future__ import annotations

from app.algorithms.expanded.params import (
    parse_knapsack,
    parse_single,
    split_pair,
)
from app.algorithms.matrix import MatrixTracer
from app.schemas.step import EventType, HighlightKind


def knapsack(items, trace: MatrixTracer, text: str):
    weights, values, capacity = parse_knapsack(text)
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    rows = [f"前 {i} 件" for i in range(n + 1)]
    cols = [str(w) for w in range(capacity + 1)]

    trace.sync(
        dp,
        EventType.INIT,
        f"容量 {capacity}，先看前 0 件：价值全是 0",
        row_labels=rows,
        col_labels=cols,
        capacity=capacity,
    )

    for i in range(1, n + 1):
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if weights[i - 1] <= w:
                take = values[i - 1] + dp[i - 1][w - weights[i - 1]]
                if take > dp[i][w]:
                    dp[i][w] = take
            trace.sync(
                dp,
                EventType.WRITE,
                f"前 {i} 件、容量 {w}：最大价值 {dp[i][w]}",
                highlights=[(i, w)],
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"最大价值是 {dp[n][capacity]}",
        highlights=[(n, capacity)],
        kind=HighlightKind.SORTED,
        value=dp[n][capacity],
    )


def lcs(items, trace: MatrixTracer, text: str):
    first, second = split_pair(text)
    n, m = len(first), len(second)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    rows: list[str | None] = [""] + list(first)
    cols: list[str | None] = [""] + list(second)

    trace.sync(
        dp,
        EventType.INIT,
        f"求 {first!r} 与 {second!r} 的最长公共子序列",
        row_labels=rows,
        col_labels=cols,
    )

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if first[i - 1] == second[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                note = f"{first[i - 1]} 相同，取左上角 + 1"
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                note = "不同，取上方和左方的较大值"
            trace.sync(
                dp,
                EventType.WRITE,
                f"前 {i} 个与前 {j} 个：LCS 长度 {dp[i][j]}（{note}）",
                highlights=[(i, j)],
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"最长公共子序列长度 {dp[n][m]}",
        highlights=[(n, m)],
        kind=HighlightKind.SORTED,
        value=dp[n][m],
    )


def edit_distance(items, trace: MatrixTracer, text: str):
    first, second = split_pair(text)
    n, m = len(first), len(second)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    rows: list[str | None] = [""] + list(first)
    cols: list[str | None] = [""] + list(second)

    trace.sync(
        dp,
        EventType.INIT,
        f"把 {first!r} 变成 {second!r} 最少要几步",
        row_labels=rows,
        col_labels=cols,
    )

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if first[i - 1] == second[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j - 1] + cost,
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
            )
            action = "相同" if cost == 0 else "替换或对齐"
            trace.sync(
                dp,
                EventType.WRITE,
                f"前 {i} 个与前 {j} 个：最少 {dp[i][j]} 步（{action}）",
                highlights=[(i, j)],
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"编辑距离是 {dp[n][m]}",
        highlights=[(n, m)],
        kind=HighlightKind.SORTED,
        value=dp[n][m],
    )


def lis(items, trace: MatrixTracer):
    values = list(items)
    n = len(values)
    dp = [1] * n
    best = 0

    trace.sync(
        [values, dp],
        EventType.INIT,
        f"序列长度 {n}，先假设每个位置自己就是长度 1 的子序列",
        row_labels=["序列", "dp"],
    )

    for i in range(n):
        for j in range(i):
            if values[j] < values[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
        trace.sync(
            [values, dp],
            EventType.WRITE,
            f"以 {values[i]} 结尾的最长递增子序列长度是 {dp[i]}",
            highlights=[(0, i), (1, i)],
        )
        if dp[i] > dp[best]:
            best = i

    trace.sync(
        [values, dp],
        EventType.DONE,
        f"最长递增子序列长度 {dp[best]}",
        highlights=[(1, best)],
        kind=HighlightKind.SORTED,
        value=dp[best],
    )


def matrix_chain(items, trace: MatrixTracer):
    dims = list(items)
    n = len(dims) - 1
    dp: list[list[int | str]] = [["" for _ in range(n)] for _ in range(n)]
    for i in range(n):
        dp[i][i] = 0
    labels = [f"M{i + 1}" for i in range(n)]

    trace.sync(
        dp,
        EventType.INIT,
        f"{n} 个矩阵连乘，维度是 {dims}",
        row_labels=labels,
        col_labels=labels,
    )

    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            best: int | None = None
            for k in range(i, j):
                cost = dp[i][k] + dp[k + 1][j] + dims[i] * dims[k + 1] * dims[j + 1]
                if best is None or cost < best:
                    best = cost
            dp[i][j] = best if best is not None else 0
            trace.sync(
                dp,
                EventType.WRITE,
                f"M{i + 1}..M{j + 1} 最少需要 {dp[i][j]} 次乘法",
                highlights=[(i, j)],
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"全部矩阵连乘最少需要 {dp[0][n - 1]} 次乘法",
        highlights=[(0, n - 1)],
        kind=HighlightKind.SORTED,
        value=dp[0][n - 1],
    )


def longest_palindrome(items, trace: MatrixTracer, text: str):
    s = parse_single(text)
    n = len(s)
    dp = [[False] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = True
    best_start, best_len = 0, 1
    labels: list[str | None] = list(s)

    trace.sync(
        dp,
        EventType.INIT,
        f"字符串 {s!r}，单字符本身都是回文",
        row_labels=labels,
        col_labels=labels,
    )

    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            if s[i] == s[j] and (length == 2 or dp[i + 1][j - 1]):
                dp[i][j] = True
                if length > best_len:
                    best_len = length
                    best_start = i
            trace.sync(
                dp,
                EventType.WRITE,
                f"{s[i]}..{s[j]} {'是' if dp[i][j] else '不是'}回文",
                highlights=[(i, j)],
            )

    trace.sync(
        dp,
        EventType.DONE,
        f"最长回文子串是 {s[best_start:best_start + best_len]!r}，长度 {best_len}",
        highlights=[(best_start, best_start + best_len - 1)],
        kind=HighlightKind.SORTED,
        value=best_len,
    )
