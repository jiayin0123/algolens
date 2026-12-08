from __future__ import annotations

from fastapi import APIRouter
from pydantic import ValidationError

from app.algorithms.registry import get_spec, list_specs
from app.core.errors import to_input_invalid
from app.schemas.run import AlgorithmSummary, RunRequest, RunResponse
from app.services.executor import execute

router = APIRouter()


@router.get("/algorithms", response_model=list[AlgorithmSummary], tags=["catalog"])
def list_algorithms() -> list[AlgorithmSummary]:
    return [
        AlgorithmSummary(
            slug=spec.slug,
            name=spec.name,
            category=spec.category,
            difficulty=spec.difficulty,
        )
        for spec in list_specs()
    ]


@router.post("/algorithms/{slug}/run", response_model=RunResponse, tags=["runs"])
def run_algorithm(slug: str, body: RunRequest) -> RunResponse:
    """跑一次算法。参数模型由算法自己声明，校验失败逐字段报错。"""
    spec = get_spec(slug)
    try:
        params = spec.params_model.model_validate(body.params)
    except ValidationError as exc:
        raise to_input_invalid(exc) from exc
    return execute(spec, params, body.options.max_steps)
