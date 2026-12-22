"""回溯：把「做选择 → 递归 → 撤销」的每一步留在帧里。"""

from __future__ import annotations

from app.algorithms.base import Tracer
from app.algorithms.expanded.params import parse_combination, parse_n
from app.algorithms.matrix import MatrixTracer
from app.schemas.step import EventType, HighlightKind


def permutations(items, trace: Tracer):
    values = items
    n = len(values)

    trace.init(f"从 {values} 开始，依次固定每一位")

    def backtrack(start: int) -> None:
        if start == n:
            trace.mark(range(n), description=f"得到一个排列 {values}")
            return
        for index in range(start, n):
            if index != start:
                values[start], values[index] = values[index], values[start]
                trace.swap(start, index, description=f"交换 {values[start]} 与 {values[index]}，固定第 {start + 1} 位")
            backtrack(start + 1)
            if index != start:
                values[start], values[index] = values[index], values[start]
                trace.swap(start, index, description=f"回溯：把第 {start + 1} 位换回来")

    backtrack(0)
    trace.done(description="所有排列枚举完毕")


def n_queens(items, trace: MatrixTracer, text: str):
    n = parse_n(text)
    board = [["" for _ in range(n)] for _ in range(n)]
    labels = [str(index) for index in range(n)]

    trace.sync(
        board,
        EventType.INIT,
        f"{n} 皇后：逐行放置，列和两条对角线都不能冲突",
        row_labels=labels,
        col_labels=labels,
    )

    def safe(row: int, col: int) -> bool:
        for placed_row in range(row):
            for placed_col in range(n):
                if board[placed_row][placed_col] == "Q" and (
                    placed_col == col or abs(placed_row - row) == abs(placed_col - col)
                ):
                    return False
        return True

    def place(row: int) -> None:
        if row == n:
            trace.sync(
                board,
                EventType.MARK_SORTED,
                f"找到一个解：第 {row} 行全部放好",
                kind=HighlightKind.SORTED,
            )
            return
        for col in range(n):
            if safe(row, col):
                board[row][col] = "Q"
                trace.sync(
                    board,
                    EventType.PUSH,
                    f"在第 {row + 1} 行、第 {col + 1} 列放皇后",
                    highlights=[(row, col)],
                )
                place(row + 1)
                board[row][col] = ""
                trace.sync(
                    board,
                    EventType.POP,
                    f"撤回第 {row + 1} 行、第 {col + 1} 列的皇后",
                    highlights=[(row, col)],
                )

    place(0)
    trace.sync(board, EventType.DONE, f"{n} 皇后搜索结束")


def combination_sum(items, trace: MatrixTracer, text: str):
    candidates, target = parse_combination(text)
    candidates = sorted(candidates)
    path: list[int] = []
    row_labels = ["候选", "当前组合"]

    trace.sync(
        [candidates, []],
        EventType.INIT,
        f"从 {candidates} 里选数，凑出 {target}",
        row_labels=row_labels,
    )

    def backtrack(remain: int, start: int) -> None:
        trace.sync(
            [candidates, list(path)],
            EventType.COMPARE,
            f"当前组合 {path}，还差 {remain}",
            highlights=[(1, index) for index in range(len(path))],
            kind=HighlightKind.COMPARE,
        )
        if remain == 0:
            trace.sync(
                [candidates, list(path)],
                EventType.MARK_SORTED,
                f"找到一个组合 {path}",
                highlights=[(1, index) for index in range(len(path))],
                kind=HighlightKind.SORTED,
            )
            return
        for index in range(start, len(candidates)):
            if candidates[index] > remain:
                break
            path.append(candidates[index])
            trace.sync(
                [candidates, list(path)],
                EventType.PUSH,
                f"选入 {candidates[index]}",
                highlights=[(0, index), (1, len(path) - 1)],
            )
            backtrack(remain - candidates[index], index)
            path.pop()

    backtrack(target, 0)
    trace.sync([candidates, []], EventType.DONE, "搜索结束")
