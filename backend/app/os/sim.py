"""模拟记录器。

只有 80 行，刻意不做"通用模拟引擎"。
六个实验的推进逻辑差别太大（离散事件 / 时间片 / 并发交错），
抽象一个共同的引擎只会得到一个塞满 if 的空壳。

这里提供的只有一件事：**每一步存全量快照**。
这一条保证回退、跳转、历史恢复都是 O(1)，不需要重放。
"""

from __future__ import annotations

from typing import Callable

from app.schemas.scheduling import ScheduleState, ScheduleStep

MAX_STEPS = 400


class Simulation:
    def __init__(self, max_steps: int = MAX_STEPS) -> None:
        self.steps: list[ScheduleStep] = []
        self.truncated = False
        self._max = max_steps

    def emit(
        self,
        event: str,
        description: str,
        state: ScheduleState,
        highlights: list[str] | None = None,
    ) -> None:
        if len(self.steps) >= self._max:
            self.truncated = True
            return

        self.steps.append(
            ScheduleStep(
                step=len(self.steps) + 1,
                event=event,  # type: ignore[arg-type]
                description=description[:200],
                # 全量快照：state 是新建的对象，不是引用
                state=state.model_copy(deep=True),
                highlights=highlights or [],
            )
        )

    @property
    def count(self) -> int:
        return len(self.steps)


def snapshot(
    *,
    time: int,
    processes,
    cpu: str | None,
    ready: list[str],
    gantt,
    quantum_left: int | None = None,
) -> ScheduleState:
    """构造一份快照。所有列表都复制一份，避免调用方后续改动污染历史。"""
    return ScheduleState(
        time=time,
        processes=[p.model_copy(deep=True) for p in processes],
        cpu=cpu,
        ready=list(ready),
        gantt=[g.model_copy() for g in gantt],
        quantum_left=quantum_left,
    )


def build_steps(run: Callable[[Simulation], None]) -> Simulation:
    sim = Simulation()
    run(sim)
    return sim