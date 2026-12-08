"""死锁演示：两个线程、两把锁。

关键设计：**执行顺序是写死的脚本，不是真实跑线程。**

为什么不用真线程：
    真实线程的调度由操作系统决定，竞态和死锁都是概率事件——
    同一个演示可能十次里只死锁一次，学生看到的是"这次没事"，
    学到的东西正好是反的。

    教学需要的是**最坏的那个交错**，所以这里把顺序钉死，
    并在页面上明确标注"这是刻意安排的顺序"。

死锁检测用的是等待关系图找环：
    每个线程最多等一把锁，每把锁最多被一个线程持有，
    所以"等待者 → 持有者"是一个函数式图，找环只需要沿着链走一遍。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app.schemas.deadlock import (
    DeadlockDemoSummary,
    DeadlockRunResponse,
    DeadlockState,
    DeadlockStep,
    DeadlockThread,
    LockInfo,
)


@dataclass(frozen=True, slots=True)
class Action:
    thread: str
    kind: str  # acquire / release
    lock: str

    def label(self) -> str:
        verb = "申请" if self.kind == "acquire" else "释放"
        return f"{self.thread} {verb}锁 {self.lock}"


@dataclass(frozen=True, slots=True)
class Demo:
    slug: str
    title: str
    summary: str
    outcome: str  # deadlock / safe
    threads: tuple[str, ...]
    locks: tuple[str, ...]
    actions: tuple[Action, ...]


CLASSIC = Demo(
    slug="classic",
    title="交叉加锁导致死锁",
    summary="T1 先拿 A 再拿 B，T2 先拿 B 再拿 A。两人各持一把、各等对方那把——环形成，谁也无法推进。",
    outcome="deadlock",
    threads=("T1", "T2"),
    locks=("A", "B"),
    actions=(
        Action("T1", "acquire", "A"),
        Action("T2", "acquire", "B"),
        Action("T1", "acquire", "B"),
        Action("T2", "acquire", "A"),
    ),
)

ORDERED = Demo(
    slug="ordered",
    title="统一加锁顺序",
    summary="两个线程都按 A → B 的顺序申请。第一个拿到 A 的人会顺利拿完两把，另一个只在边上等——不会成环。",
    outcome="safe",
    threads=("T1", "T2"),
    locks=("A", "B"),
    actions=(
        Action("T1", "acquire", "A"),
        Action("T2", "acquire", "A"),
        Action("T1", "acquire", "B"),
        Action("T1", "release", "A"),
        Action("T2", "acquire", "B"),
        Action("T1", "release", "B"),
        Action("T2", "release", "A"),
        Action("T2", "release", "B"),
    ),
)

DEMOS: dict[str, Demo] = {demo.slug: demo for demo in (CLASSIC, ORDERED)}


def summaries() -> list[DeadlockDemoSummary]:
    return [
        DeadlockDemoSummary(
            slug=demo.slug,
            title=demo.title,
            summary=demo.summary,
            outcome=demo.outcome,  # type: ignore[arg-type]
        )
        for demo in DEMOS.values()
    ]


@dataclass
class _World:
    threads: list[DeadlockThread]
    locks: list[LockInfo]
    wait_for: list[list[str]] = field(default_factory=list)

    def thread(self, tid: str) -> DeadlockThread:
        return next(t for t in self.threads if t.id == tid)

    def lock(self, name: str) -> LockInfo:
        return next(lock for lock in self.locks if lock.name == name)

    def rebuild_wait_for(self) -> None:
        """等待关系 = 每个阻塞线程 → 它那把锁的持有者。"""
        self.wait_for = []
        for thread in self.threads:
            if thread.status == "blocked" and thread.blocked_on:
                lock = self.lock(thread.blocked_on)
                if lock.held_by:
                    self.wait_for.append([thread.id, lock.held_by])

    def find_cycle(self) -> list[str]:
        """沿"等待者 → 持有者"走，走到重复节点就是环。"""
        graph = {waiter: holder for waiter, holder in self.wait_for}
        for start in graph:
            seen: list[str] = []
            node = start
            while node in graph:
                if node in seen:
                    return seen[seen.index(node) :]
                seen.append(node)
                node = graph[node]
        return []

    def snapshot(self) -> DeadlockState:
        self.rebuild_wait_for()
        cycle = self.find_cycle()
        return DeadlockState(
            threads=[thread.model_copy(deep=True) for thread in self.threads],
            locks=[lock.model_copy(deep=True) for lock in self.locks],
            wait_for=[list(pair) for pair in self.wait_for],
            cycle=cycle,
            deadlocked=bool(cycle),
        )


def run(demo: Demo) -> DeadlockRunResponse:
    world = _World(
        threads=[DeadlockThread(id=tid, name=f"线程 {tid}") for tid in demo.threads],
        locks=[LockInfo(name=name) for name in demo.locks],
    )

    steps: list[DeadlockStep] = []

    def emit(
        event: str,
        description: str,
        thread_id: str | None = None,
        highlights: list[str] | None = None,
    ) -> None:
        steps.append(
            DeadlockStep(
                step=len(steps) + 1,
                event=event,  # type: ignore[arg-type]
                thread_id=thread_id,
                description=description[:200],
                state=world.snapshot(),
                highlights=highlights or [],
            )
        )

    emit("done" if not demo.actions else "acquire", f"演示开始：{demo.summary}")

    for action in demo.actions:
        thread = world.thread(action.thread)
        lock = world.lock(action.lock)

        if action.kind == "acquire":
            if lock.held_by is None:
                lock.held_by = thread.id
                thread.held.append(lock.name)
                emit(
                    "acquire",
                    f"{thread.id} 拿到锁 {lock.name}",
                    thread.id,
                    [f"thread:{thread.id}", f"lock:{lock.name}"],
                )
            else:
                thread.status = "blocked"
                thread.blocked_on = lock.name
                if thread.id not in lock.waiting:
                    lock.waiting.append(thread.id)
                state = world.snapshot()
                if state.deadlocked:
                    # 死锁成立后，后面的脚本动作已经不可能发生
                    emit(
                        "deadlock",
                        f"{thread.id} 想拿锁 {lock.name}，但它被 {lock.held_by} 持有——"
                        f"等待关系成环，死锁形成",
                        thread.id,
                        [
                            f"thread:{thread.id}",
                            f"lock:{lock.name}",
                            f"wait:{thread.id}->{lock.held_by}",
                        ],
                    )
                    break
                emit(
                    "block",
                    f"{thread.id} 想拿锁 {lock.name}，但它被 {lock.held_by} 持有，只能阻塞等待",
                    thread.id,
                    [
                        f"thread:{thread.id}",
                        f"lock:{lock.name}",
                        f"wait:{thread.id}->{lock.held_by}",
                    ],
                )
        else:
            if lock.held_by == thread.id:
                lock.held_by = None
                if lock.name in thread.held:
                    thread.held.remove(lock.name)
                emit(
                    "release",
                    f"{thread.id} 释放锁 {lock.name}",
                    thread.id,
                    [f"thread:{thread.id}", f"lock:{lock.name}"],
                )

                # 有人在排队就唤醒队首，让它直接拿到
                while lock.waiting:
                    waiter_id = lock.waiting[0]
                    waiter = world.thread(waiter_id)
                    if waiter.status != "blocked" or waiter.blocked_on != lock.name:
                        lock.waiting.pop(0)
                        continue
                    lock.waiting.pop(0)
                    lock.held_by = waiter_id
                    waiter.held.append(lock.name)
                    waiter.status = "running"
                    waiter.blocked_on = None
                    emit(
                        "wake",
                        f"锁 {lock.name} 空闲了，{waiter_id} 被唤醒并拿到它",
                        waiter_id,
                        [f"thread:{waiter_id}", f"lock:{lock.name}"],
                    )
                    break

    final = world.snapshot()
    if final.deadlocked:
        cycle_text = " → ".join(final.cycle + [final.cycle[0]]) if final.cycle else ""
        emit(
            "done",
            f"死锁成立：{cycle_text} 形成环形等待，没有外力介入永远解不开",
        )
    else:
        unfinished = [t.id for t in world.threads if t.status == "blocked"]
        if unfinished:
            emit("done", f"演示结束，仍在等待的线程：{'、'.join(unfinished)}")
        else:
            emit("done", "演示结束，所有线程都正常完成")

    return DeadlockRunResponse(
        slug=demo.slug,
        title=demo.title,
        summary=demo.summary,
        outcome=demo.outcome,  # type: ignore[arg-type]
        script=[action.label() for action in demo.actions],
        steps=steps,
        total_steps=len(steps),
    )


def get_demo(slug: str) -> Demo:
    demo = DEMOS.get(slug)
    if demo is None:
        from app.core.errors import AlgorithmNotFound

        raise AlgorithmNotFound(
            f"没有这个死锁演示：{slug}",
            hint="可用演示见 GET /api/v1/deadlock",
        )
    return demo