"""死锁的步骤协议。

和调度一样，这里没有"正在执行的代码行"，所以不复用 Step。
死锁要看的是三样东西：
1. 每个线程此刻在干什么（运行 / 阻塞在等哪把锁）
2. 每把锁被谁持有、谁在排队
3. **等待关系图**——环一旦形成就是死锁
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DeadlockEvent = Literal["acquire", "block", "release", "wake", "deadlock", "done"]

ThreadStatus = Literal["running", "blocked", "done"]


class DeadlockThread(BaseModel):
    id: str
    name: str
    status: ThreadStatus = "running"
    """阻塞时在等哪把锁"""
    blocked_on: str | None = None
    """已经持有的锁"""
    held: list[str] = Field(default_factory=list)


class LockInfo(BaseModel):
    name: str
    held_by: str | None = None
    """排队等这把锁的线程，先进先出"""
    waiting: list[str] = Field(default_factory=list)


class DeadlockState(BaseModel):
    kind: Literal["deadlock"] = "deadlock"
    threads: list[DeadlockThread] = Field(default_factory=list)
    locks: list[LockInfo] = Field(default_factory=list)
    """等待关系：[等待者, 持有者]。这就是"资源分配图"里线程那一层"""
    wait_for: list[list[str]] = Field(default_factory=list)
    """检测到的环（线程 id 序列）；空表示没有死锁"""
    cycle: list[str] = Field(default_factory=list)
    deadlocked: bool = False


class DeadlockStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int = Field(ge=1)
    event: DeadlockEvent
    thread_id: str | None = None
    description: str = Field(min_length=1, max_length=200)
    state: DeadlockState
    highlights: list[str] = Field(
        default_factory=list,
        description="语义地址：thread:T1 / lock:A / wait:T1->T2",
    )


class DeadlockDemoSummary(BaseModel):
    slug: str
    title: str
    summary: str
    outcome: Literal["deadlock", "safe"]


class DeadlockRunResponse(BaseModel):
    slug: str
    title: str
    summary: str
    outcome: Literal["deadlock", "safe"]
    """演示的调度顺序（教学用，刻意写死）"""
    script: list[str]
    steps: list[DeadlockStep]
    total_steps: int