"""二维表记录器：DP 表、字符串表、哈希桶、并查集表都用它。"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from app.algorithms.trace_core import TraceCore
from app.schemas.step import EventType, Highlight, HighlightKind, MatrixState


class MatrixTracer(TraceCore):
    def __init__(self, fn: Any, max_steps: int = 2000) -> None:
        super().__init__(fn, max_steps)
        self.rows: list[list[Any]] = []
        self.row_labels: list[str | None] | None = None
        self.col_labels: list[str | None] | None = None

    def _state(self) -> MatrixState:
        return MatrixState(
            rows=[list(row) for row in self.rows],
            row_labels=list(self.row_labels) if self.row_labels is not None else None,
            col_labels=list(self.col_labels) if self.col_labels is not None else None,
        )

    def sync(
        self,
        rows: Iterable[Iterable[Any]],
        event: EventType,
        description: str,
        highlights: Iterable[tuple[int, int]] | None = None,
        kind: HighlightKind = HighlightKind.ACTIVE,
        row_labels: list[str | None] | None = None,
        col_labels: list[str | None] | None = None,
        **variables: Any,
    ) -> None:
        self.rows = [list(row) for row in rows]
        if row_labels is not None:
            self.row_labels = list(row_labels)
        if col_labels is not None:
            self.col_labels = list(col_labels)

        marks = [
            Highlight(target=f"matrix[{row}][{col}]", kind=kind)
            for row, col in (highlights or [])
        ]
        self._emit(event, self._here(), description, marks, variables)
