from __future__ import annotations

from fastapi import APIRouter

from app.core.errors import ApiError
from app.os.scheduling import ALGORITHMS, compare, simulate
from app.schemas.scheduling import (
    AlgorithmSummary,
    CompareResponse,
    ScheduleParams,
    ScheduleRunResponse,
)

router = APIRouter()


@router.get("/scheduling/algorithms", response_model=list[AlgorithmSummary], tags=["scheduling"])
def list_algorithms() -> list[AlgorithmSummary]:
    return [
        AlgorithmSummary(
            slug=slug,
            label=str(meta["label"]),
            description=str(meta["description"]),
            preemptive=bool(meta["preemptive"]),
            hint=str(meta["hint"]),
        )
        for slug, meta in ALGORITHMS.items()
    ]


def _validate(params: ScheduleParams) -> None:
    pids = [p.pid for p in params.processes]
    if len(set(pids)) != len(pids):
        raise ApiError(
            "进程编号不能重复",
            field="params.processes",
            hint="每个进程要有唯一的 PID，例如 P1 / P2 / P3",
        )


@router.post("/scheduling/{slug}/run", response_model=ScheduleRunResponse, tags=["scheduling"])
def run_scheduling(slug: str, body: ScheduleParams) -> ScheduleRunResponse:
    if slug not in ALGORITHMS:
        raise ApiError(
            f"没有这个调度算法：{slug}",
            code="NOT_FOUND",
            status_code=404,
            hint=f"可用：{'、'.join(ALGORITHMS)}",
        )
    _validate(body)
    return simulate(slug, body.processes, body.quantum)


@router.post("/scheduling/compare", response_model=CompareResponse, tags=["scheduling"])
def compare_scheduling(body: ScheduleParams) -> CompareResponse:
    """同一组进程跑全部四种算法，用于横向对比。"""
    _validate(body)
    return CompareResponse(
        quantum=body.quantum,
        processes=body.processes,
        entries=compare(body.processes, body.quantum),
    )