"""函数实验室的步骤协议。

和算法模块的 Step **刻意分开**：
- 算法的 state 是"数据结构的形态"（数组/栈/树/图）
- 函数的 state 是"调用栈"——一组帧，每个帧有自己的局部变量

分开的另一个原因：算法需要手写 trace 埋点来表达语义（"这是一次比较"），
而函数执行只关心执行事实（调用/行/返回），这些能从 sys.settrace 自动拿到。
两套机制不该混在一个协议里。
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Frame(BaseModel):
    """一个栈帧：函数 + 它此刻的局部变量。"""

    id: str = Field(description="f1/f2…，单调递增，递归时也不重复")
    function: str = Field(description="函数名；模块级帧是 <module>")
    line: int = Field(ge=0, description="该帧当前执行行，1 起；模块帧可能为 0")
    locals: dict[str, str] = Field(
        default_factory=dict,
        description="变量名 → 显示值。统一是字符串，避免不可序列化对象漏出去",
    )
    returned: str | None = Field(default=None, description="该帧的返回值")
    status: Literal["running", "returned"] = "running"


class FunctionState(BaseModel):
    kind: Literal["call-stack"] = "call-stack"

    frames: list[Frame] = Field(
        default_factory=list,
        description="栈底在前、栈顶在末尾。最后一个是当前正在执行的帧",
    )
    globals: dict[str, str] = Field(
        default_factory=dict, description="模块级变量，来自 <module> 帧"
    )


class FunctionStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int = Field(ge=1)
    event: Literal["call", "line", "return", "done"]
    code_line: int = Field(ge=1, description="相对 code.lines 的 1 起行号")
    frame_id: str | None = Field(default=None, description="本步作用在哪一帧")
    description: str = Field(min_length=1, max_length=200)
    state: FunctionState
    changed: list[str] = Field(
        default_factory=list, description="本步新增/变化的变量名，用于驱动动画"
    )


class FunctionSummary(BaseModel):
    slug: str
    title: str
    summary: str
    difficulty: Literal["beginner", "intermediate", "advanced"]
    """属于哪个主题，前端按它分组"""
    topic: str = "calls"
    available: bool = True


class FunctionDetail(BaseModel):
    slug: str
    title: str
    summary: str
    difficulty: Literal["beginner", "intermediate", "advanced"]
    """所属主题的 id 与显示名，页面面包屑用"""
    topic: str = "calls"
    topic_name: str = "函数调用"
    code_lines: list[str]


class FunctionRunResponse(BaseModel):
    slug: str
    title: str
    language: Literal["python"] = "python"
    code_lines: list[str]
    steps: list[FunctionStep]
    total_steps: int