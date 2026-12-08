from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.step import CodeBlock, Step


class RunOptions(BaseModel):
    max_steps: int = Field(default=2000, ge=1, le=5000)


class RunRequest(BaseModel):
    params: dict[str, Any] = Field(default_factory=dict)
    options: RunOptions = Field(default_factory=RunOptions)


class RunResponse(BaseModel):
    slug: str
    filename: str
    code: CodeBlock
    steps: list[Step]
    result: dict[str, Any]
    total_steps: int
    truncated: bool
    duration_ms: float


class AlgorithmSummary(BaseModel):
    slug: str
    name: str
    category: str
    difficulty: str
