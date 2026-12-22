"""字符串算法：用表把文本、模式和中间结果对齐展示。"""

from __future__ import annotations

from app.algorithms.expanded.params import parse_single, split_pair
from app.algorithms.matrix import MatrixTracer
from app.schemas.step import EventType, HighlightKind


def kmp(items, trace: MatrixTracer, text: str):
    text_value, pattern = split_pair(text)
    n, m = len(text_value), len(pattern)
    pi = [0] * m
    row_labels = ["文本", "模式", "next"]
    rows = [list(text_value), list(pattern), pi]

    trace.sync(
        rows,
        EventType.INIT,
        f"模式 {pattern!r} 的前缀函数",
        row_labels=row_labels,
    )

    for i in range(1, m):
        j = pi[i - 1]
        while j > 0 and pattern[i] != pattern[j]:
            j = pi[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
        pi[i] = j
        trace.sync(
            [list(text_value), list(pattern), pi],
            EventType.WRITE,
            f"next[{i}] = {j}",
            highlights=[(2, i)],
        )

    j = 0
    for i, char in enumerate(text_value):
        while j > 0 and char != pattern[j]:
            j = pi[j - 1]
        if char == pattern[j]:
            j += 1
        trace.sync(
            [list(text_value), list(pattern), pi],
            EventType.COMPARE,
            f"扫描文本第 {i} 位，模式匹配到第 {j} 位",
            highlights=[(0, i), (1, max(j - 1, 0))],
            kind=HighlightKind.COMPARE,
        )
        if j == m:
            trace.sync(
                [list(text_value), list(pattern), pi],
                EventType.MARK_SORTED,
                f"在位置 {i - m + 1} 找到模式",
                highlights=[(0, k) for k in range(i - m + 1, i + 1)]
                + [(1, k) for k in range(m)],
                kind=HighlightKind.SORTED,
            )
            j = pi[j - 1]

    trace.sync(
        [list(text_value), list(pattern), pi],
        EventType.DONE,
        "扫描结束",
        kind=HighlightKind.SORTED,
    )


def rabin_karp(items, trace: MatrixTracer, text: str):
    text_value, pattern = split_pair(text)
    n, m = len(text_value), len(pattern)
    rows = [list(text_value), list(pattern)]
    row_labels = ["文本", "模式"]
    base = 257
    pattern_hash = 0
    for char in pattern:
        pattern_hash = pattern_hash * base + ord(char)

    trace.sync(
        rows,
        EventType.INIT,
        f"模式 {pattern!r} 的初始哈希 {pattern_hash}",
        row_labels=row_labels,
        pattern_hash=pattern_hash,
    )

    high = base ** (m - 1) if m > 0 else 1
    window_hash = 0
    for index in range(m):
        if index < n:
            window_hash = window_hash * base + ord(text_value[index])

    for start in range(n - m + 1):
        if start > 0:
            window_hash = (window_hash - ord(text_value[start - 1]) * high) * base + ord(
                text_value[start + m - 1]
            )
        equal = window_hash == pattern_hash
        trace.sync(
            rows,
            EventType.COMPARE,
            f"窗口 {start} 的哈希 {window_hash} {'等于' if equal else '不等于'} 模式哈希 {pattern_hash}",
            highlights=[(0, start + offset) for offset in range(m)]
            + [(1, offset) for offset in range(m)],
            kind=HighlightKind.COMPARE,
            window_hash=window_hash,
        )
        if equal and text_value[start:start + m] == pattern:
            trace.sync(
                rows,
                EventType.MARK_SORTED,
                f"在位置 {start} 找到模式",
                highlights=[(0, start + offset) for offset in range(m)]
                + [(1, offset) for offset in range(m)],
                kind=HighlightKind.SORTED,
            )

    trace.sync(
        rows,
        EventType.DONE,
        "扫描结束",
        kind=HighlightKind.SORTED,
    )


def manacher(items, trace: MatrixTracer, text: str):
    value = parse_single(text)
    transformed = "#" + "#".join(value) + "#"
    n = len(transformed)
    radius = [0] * n
    center = right = 0
    row_labels = ["变换串", "半径"]

    trace.sync(
        [list(transformed), radius],
        EventType.INIT,
        f"把 {value!r} 插入分隔符后求每个中心的回文半径",
        row_labels=row_labels,
    )

    for i in range(n):
        if i < right:
            mirror = 2 * center - i
            radius[i] = min(right - i, radius[mirror]) if mirror >= 0 else 0
        while (
            i - radius[i] - 1 >= 0
            and i + radius[i] + 1 < n
            and transformed[i - radius[i] - 1] == transformed[i + radius[i] + 1]
        ):
            radius[i] += 1
        if i + radius[i] > right:
            center, right = i, i + radius[i]
        trace.sync(
            [list(transformed), radius],
            EventType.WRITE,
            f"中心 {i}（{transformed[i]}）的回文半径是 {radius[i]}",
            highlights=[(1, i)],
        )

    best = max(range(n), key=lambda index: radius[index])
    length = radius[best]
    start = (best - length) // 2
    trace.sync(
        [list(transformed), radius],
        EventType.DONE,
        f"最长回文子串是 {value[start:start + length]!r}，长度 {length}",
        highlights=[(1, best)],
        kind=HighlightKind.SORTED,
        value=length,
    )
