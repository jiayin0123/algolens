from __future__ import annotations

from app.core.errors import AlgorithmNotFound
from app.functions.demos import DEMOS, TOPICS, Demo
from app.schemas.function_step import FunctionSummary


def list_topics() -> list[dict]:
    return TOPICS


def list_summaries() -> list[FunctionSummary]:
    return [
        FunctionSummary(
            slug=demo.slug,
            title=demo.title,
            summary=demo.summary,
            difficulty=demo.difficulty,  # type: ignore[arg-type]
            topic=demo.topic,
            available=True,
        )
        for demo in DEMOS.values()
    ]


def get_demo(slug: str) -> Demo:
    demo = DEMOS.get(slug)
    if demo is None:
        raise AlgorithmNotFound(
            f"没有这个函数实验：{slug}",
            hint="可用实验见 GET /api/v1/functions",
        )
    return demo