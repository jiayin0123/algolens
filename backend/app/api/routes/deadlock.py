from __future__ import annotations

from fastapi import APIRouter

from app.os.deadlock import get_demo, run, summaries
from app.schemas.deadlock import DeadlockDemoSummary, DeadlockRunResponse

router = APIRouter()


@router.get("/deadlock", response_model=list[DeadlockDemoSummary], tags=["deadlock"])
def list_demos() -> list[DeadlockDemoSummary]:
    return summaries()


@router.post("/deadlock/{slug}/run", response_model=DeadlockRunResponse, tags=["deadlock"])
def run_demo(slug: str) -> DeadlockRunResponse:
    """跑一遍死锁演示。

    执行顺序是**写死的脚本**，不是真实线程调度——教学需要的是最坏的那个交错，
    而真实线程每次跑出来的顺序都不一样。
    """
    return run(get_demo(slug))