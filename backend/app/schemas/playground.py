"""自定义代码区的协议。

和算法模块 / 函数实验室**刻意分开**：
- 算法的 state 是作者手工埋点写出来的语义（"这是一次比较"）
- 函数实验室只关心调用栈，值统一转成字符串
- 这里两者都要：既要有调用栈，又要把用户的值还原成可视化形态

为什么单独一份而不是复用 FunctionStep：
    字段集合已经不同（viz / output / highlights），强行合并会让
    "函数实验室"被迫携带一堆 null 字段，前端判断也跟着变脏。
    但 Frame 是同一个东西，直接复用，避免两边各写一份。

前端镜像在 frontend/src/types/playground.ts。
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.function_step import Frame
from app.schemas.step import Highlight, State

# 代码长度上限：够写 200 行，又不至于把请求体撑爆
MAX_CODE_CHARS = 8000


class PlaygroundOptions(BaseModel):
    max_steps: int = Field(default=400, ge=10, le=2000)
    """墙钟预算（毫秒）。子进程自己会在到点时中断，父进程再加一层兜底。"""
    timeout_ms: int = Field(default=4000, ge=500, le=8000)


class PlaygroundRequest(BaseModel):
    code: str = Field(min_length=1, max_length=MAX_CODE_CHARS)
    options: PlaygroundOptions = Field(default_factory=PlaygroundOptions)


class PlaygroundError(BaseModel):
    """执行失败。语法错误和运行时异常都走这里，只是 type 不同。"""

    type: str = Field(description="SyntaxError / ZeroDivisionError / Timeout / MemoryError…")
    message: str
    line: int | None = Field(default=None, description="出错行（1 起），语法错误也能给出")
    detail: str | None = Field(default=None, description="出错那一行的源码，便于定位")


class PlaygroundView(BaseModel):
    """一张候选图：主舞台 + 卫星卡共用这个结构。

    为什么要并列多个而不是只挑一个：`deque`、`set`、标量在"只挑一个"的规则下
    永远赢不过 `adj`，结果是 BFS 的一半数据看不见。并列之后由用户点选升降，
    歧义交给人，不再靠猜。
    """

    name: str = Field(min_length=1)
    state: State
    role: Literal["main", "extra"] = "extra"


class PlaygroundStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int = Field(ge=1)
    event: Literal["call", "line", "return", "done", "error"]
    code_line: int = Field(ge=1)
    frame_id: str | None = None
    description: str = Field(min_length=1, max_length=200)
    frames: list[Frame] = Field(default_factory=list)
    globals: dict[str, str] = Field(default_factory=dict)
    """主舞台画的东西。None 表示"这段代码没有可画的数据结构"，
    前端降级成调用栈视图，而不是留一块白板。"""
    viz: State | None = None
    """主舞台来自哪个变量，显示在图标题上（"a" / "dp"）。"""
    viz_name: str | None = None
    """全部候选（主舞台排第一，最多 4 个）。viz 是它的第一个。"""
    views: list[PlaygroundView] = Field(default_factory=list)
    """这一步被点名的位置。来自 mark()，以及和上一步对比出来的变化。"""
    highlights: list[Highlight] = Field(default_factory=list)
    """到这一步为止的全部 print 输出（完整快照，回退不需要重算）。"""
    output: list[str] = Field(default_factory=list)
    changed: list[str] = Field(default_factory=list)


class PlaygroundResponse(BaseModel):
    language: Literal["python"] = "python"
    code_lines: list[str]
    steps: list[PlaygroundStep]
    total_steps: int
    truncated: bool = False
    duration_ms: float = 0.0
    output: list[str] = Field(default_factory=list)
    error: PlaygroundError | None = None
    """代码只定义了函数、没有调用时，自动拿一列默认数据喂了一次。
    这里记下调用表达式（形如 "quick_sort([5, 2, 9, 1, 5, 6])"），前端要明说。"""
    auto_call: str | None = None
