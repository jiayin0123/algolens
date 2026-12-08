"""调度算法可视化的步骤协议。

和算法模块的 Step **刻意分开**，原因很具体：
`Step.code_line` 是必填字段，而调度模拟**没有"正在执行的代码行"**。
强行填 1 会造出一个永远不变、毫无意义的字段。

所以这里去掉 code_line，换成结构化更强的 state：
调度要看的是"时刻 t，CPU 是谁、就绪队列是谁、时间轴长什么样"。
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ProcessState = Literal["new", "ready", "running", "terminated"]

OSTEP_EVENTS = Literal["admit", "dispatch", "preempt", "complete", "idle", "done"]


class ProcessSnapshot(BaseModel):
    """某一时刻快照里的单个进程。"""

    pid: str
    arrival: int
    burst: int
    priority: int = 0
    remaining: int
    state: ProcessState = "new"
    """已经等了多久（在就绪队列里的累计时间）"""
    wait: int = 0
    start: int | None = None
    finish: int | None = None


class GanttSlice(BaseModel):
    """时间轴上的一段。用扁平元组而不是嵌套对象：每个 step 都全量复制，嵌套会让 payload 膨胀。"""

    pid: str
    start: int
    end: int


class ScheduleState(BaseModel):
    kind: Literal["schedule"] = "schedule"
    time: int = 0
    processes: list[ProcessSnapshot] = Field(default_factory=list)
    """当前占用 CPU 的 pid；None 表示空闲"""
    cpu: str | None = None
    """就绪队列，按调度顺序排列"""
    ready: list[str] = Field(default_factory=list)
    gantt: list[GanttSlice] = Field(default_factory=list)
    """仅 RR 有用：当前时间片还剩多少"""
    quantum_left: int | None = None


class ScheduleStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int = Field(ge=1)
    event: OSTEP_EVENTS  # type: ignore[valid-type]
    description: str = Field(min_length=1, max_length=200)
    state: ScheduleState
    highlights: list[str] = Field(
        default_factory=list,
        description='语义地址：process:P1 / cpu / ready[0]',
    )


class ProcessMetrics(BaseModel):
    pid: str
    arrival: int
    burst: int
    start: int | None
    finish: int | None
    wait: int
    turnaround: int
    response: int


class ScheduleMetrics(BaseModel):
    processes: list[ProcessMetrics]
    avg_wait: float
    avg_turnaround: float
    avg_response: float
    # CPU 忙碌时间 / 总跨度
    cpu_utilization: float
    makespan: int


class ProcessSpec(BaseModel):
    pid: str = Field(min_length=1, max_length=8)
    arrival: int = Field(ge=0, le=20)
    burst: int = Field(ge=1, le=10)
    priority: int = Field(default=1, ge=1, le=9, description="数字越小优先级越高")


class ScheduleParams(BaseModel):
    processes: list[ProcessSpec] = Field(min_length=1, max_length=8)
    quantum: int = Field(default=2, ge=1, le=6, description="RR 的时间片大小")


class ScheduleRunResponse(BaseModel):
    slug: str
    label: str
    description: str
    steps: list[ScheduleStep]
    total_steps: int
    metrics: ScheduleMetrics
    quantum: int
    truncated: bool = False


class AlgorithmSummary(BaseModel):
    slug: str
    label: str
    description: str
    preemptive: bool
    hint: str


class CompareEntry(BaseModel):
    slug: str
    label: str
    metrics: ScheduleMetrics
    gantt: list[GanttSlice]


class CompareResponse(BaseModel):
    quantum: int
    processes: list[ProcessSpec]
    entries: list[CompareEntry]