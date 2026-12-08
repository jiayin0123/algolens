from __future__ import annotations

from fastapi import APIRouter

from app.functions.recorder import record
from app.functions.registry import get_demo, list_summaries, list_topics
from app.schemas.function_step import FunctionDetail, FunctionRunResponse, FunctionSummary

router = APIRouter()


@router.get("/functions", response_model=list[FunctionSummary], tags=["functions"])
def list_functions() -> list[FunctionSummary]:
    return list_summaries()


@router.get("/functions/topics", tags=["functions"])
def function_topics() -> list[dict]:
    """实验室首页的六大主题（含尚未开放的）。"""
    return list_topics()


@router.get("/functions/{slug}", response_model=FunctionDetail, tags=["functions"])
def get_function(slug: str) -> FunctionDetail:
    demo = get_demo(slug)
    topic_name = next(
        (t["name"] for t in list_topics() if t["id"] == demo.topic), demo.topic
    )
    return FunctionDetail(
        slug=demo.slug,
        title=demo.title,
        summary=demo.summary,
        difficulty=demo.difficulty,  # type: ignore[arg-type]
        topic=demo.topic,
        topic_name=topic_name,
        code_lines=demo.source.splitlines(),
    )


@router.post("/functions/{slug}/run", response_model=FunctionRunResponse, tags=["functions"])
def run_function(slug: str) -> FunctionRunResponse:
    """跑一遍演示代码，返回调用栈的完整变化过程。

    第一阶段不接受用户输入——演示代码是仓库里预置的。
    这样可以完全排除任意代码执行的攻击面。
    """
    demo = get_demo(slug)
    return record(demo)