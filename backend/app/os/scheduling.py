"""四种调度算法：FCFS / SJF / 优先级 / 时间片轮转。

两种推进方式，不能共用一个循环：
- **离散事件**（FCFS/SJF/优先级）：进程不可抢占，一次跑到底，
  只在"调度 / 完成 / 空闲"这些事件点产生步骤。
- **时间驱动**（RR）：每过一个时间单位都可能抢占，
  每个时间单位都要产生一步，否则看不到轮转。

强行统一会让其中一个变得别扭，所以这里显式分成两条路径。
"""

from __future__ import annotations

from app.os.sim import Simulation, snapshot
from app.schemas.scheduling import (
    CompareEntry,
    GanttSlice,
    ProcessMetrics,
    ProcessSpec,
    ProcessSnapshot,
    ScheduleMetrics,
    ScheduleRunResponse,
)

ALGORITHMS: dict[str, dict] = {
    "fcfs": {
        "label": "先来先服务",
        "en": "FCFS",
        "description": "按到达顺序排队，谁先到谁先跑，一旦开始就不被打断。",
        "preemptive": False,
        "hint": "最公平也最容易堵车：一个长作业会把后面全挡住",
    },
    "sjf": {
        "label": "短作业优先",
        "en": "SJF",
        "description": "每次挑预计运行时间最短的进程。平均等待时间最低，但长作业可能被饿死。",
        "preemptive": False,
        "hint": "平均等待时间最优，代价是长作业可能一直排不上",
    },
    "priority": {
        "label": "优先级调度",
        "en": "Priority",
        "description": "每次挑优先级数字最小的进程（数字越小越急）。",
        "preemptive": False,
        "hint": "紧急任务先走；低优先级进程可能饿死",
    },
    "rr": {
        "label": "时间片轮转",
        "en": "Round Robin",
        "description": "每个进程最多连续跑一个时间片，用完就让给队首。所有进程都能得到响应。",
        "preemptive": True,
        "hint": "时间片越小越公平，但切换开销越大",
    },
}


def _pick(ready: list[str], algorithm: str, by_pid: dict[str, ProcessSnapshot]) -> str:
    """从就绪队列里挑一个。

    tie-break 一律用**队列位置**，不用 pid 或到达时间——
    队列顺序本身就是调度顺序（FCFS 就是取队首，RR 抢占后重新入队的进程
    必须排在原来的队尾，不能被"重新排序"顶回队首）。
    """
    order = {pid: index for index, pid in enumerate(ready)}
    if algorithm == "sjf":
        return min(ready, key=lambda pid: (by_pid[pid].burst, order[pid]))
    if algorithm == "priority":
        return min(ready, key=lambda pid: (by_pid[pid].priority, order[pid]))
    # fcfs / rr：就是队首
    return ready[0]


def _append_gantt(gantt: list[GanttSlice], pid: str, start: int, end: int) -> None:
    """相邻且同进程的片段合并，避免时间轴被切成一堆碎块。"""
    if gantt and gantt[-1].pid == pid and gantt[-1].end == start:
        gantt[-1].end = end
    else:
        gantt.append(GanttSlice(pid=pid, start=start, end=end))


def _metrics(processes: list[ProcessSnapshot], makespan: int) -> ScheduleMetrics:
    rows: list[ProcessMetrics] = []
    for p in processes:
        finish = p.finish if p.finish is not None else 0
        start = p.start if p.start is not None else 0
        rows.append(
            ProcessMetrics(
                pid=p.pid,
                arrival=p.arrival,
                burst=p.burst,
                start=p.start,
                finish=p.finish,
                wait=p.wait,
                turnaround=finish - p.arrival,
                response=start - p.arrival,
            )
        )

    n = max(len(rows), 1)
    busy = sum(p.burst for p in processes)
    return ScheduleMetrics(
        processes=rows,
        avg_wait=round(sum(r.wait for r in rows) / n, 2),
        avg_turnaround=round(sum(r.turnaround for r in rows) / n, 2),
        avg_response=round(sum(r.response for r in rows) / n, 2),
        cpu_utilization=round(busy / makespan, 3) if makespan else 0.0,
        makespan=makespan,
    )


def simulate(
    slug: str,
    processes: list[ProcessSpec],
    quantum: int = 2,
) -> ScheduleRunResponse:
    algorithm = slug
    meta = ALGORITHMS[algorithm]

    # 工作副本：宽化为快照对象
    ps: list[ProcessSnapshot] = [
        ProcessSnapshot(
            pid=p.pid,
            arrival=p.arrival,
            burst=p.burst,
            priority=p.priority,
            remaining=p.burst,
        )
        for p in processes
    ]
    by_pid = {p.pid: p for p in ps}

    sim = Simulation()
    ready: list[str] = []
    gantt: list[GanttSlice] = []
    admitted: set[str] = set()
    ready_since: dict[str, int] = {}

    t = 0
    cpu: str | None = None
    quantum_left: int | None = None
    completed = 0
    total = len(ps)

    def snap() -> object:
        return snapshot(
            time=t,
            processes=ps,
            cpu=cpu,
            ready=ready,
            gantt=gantt,
            quantum_left=quantum_left,
        )

    sim.emit(
        "done" if total == 0 else "idle",
        f"{meta['label']}开始：{total} 个进程，t=0",
        snap(),  # type: ignore[arg-type]
    )

    guard = 0
    while completed < total and guard < 5000:
        guard += 1

        # ── 1. 把到达的进程放进就绪队列 ──
        arrivals = sorted(
            (p for p in ps if p.pid not in admitted and p.arrival <= t),
            key=lambda p: (p.arrival, p.pid),
        )
        for p in arrivals:
            admitted.add(p.pid)
            p.state = "ready"
            ready.append(p.pid)
            # 关键：等待从"到达"算起，不是从"被接纳"算起
            ready_since[p.pid] = p.arrival
            sim.emit(
                "admit",
                f"t={t}：{p.pid} 到达，进入就绪队列",
                snap(),  # type: ignore[arg-type]
                [f"process:{p.pid}", f"ready[{len(ready) - 1}]"],
            )

        if not ready and cpu is None:
            waiting = [p.arrival for p in ps if p.pid not in admitted]
            if not waiting:
                break
            t = min(waiting)
            sim.emit(
                "idle",
                f"CPU 空闲到 t={t}，等待下一个进程到达",
                snap(),  # type: ignore[arg-type]
            )
            continue

        # ── 2. 时间片轮转：时间驱动的路径 ──
        if algorithm == "rr":
            if cpu is None:
                if not ready:
                    continue
                pid = _pick(ready, "fcfs", by_pid)
                ready.remove(pid)
                p = by_pid[pid]
                p.wait += t - ready_since.get(pid, p.arrival)
                if p.start is None:
                    p.start = t
                p.state = "running"
                cpu = pid
                quantum_left = quantum
                sim.emit(
                    "dispatch",
                    f"t={t}：调度 {pid}，时间片 {quantum}",
                    snap(),  # type: ignore[arg-type]
                    [f"process:{pid}", "cpu", f"ready[{len(ready) - 1}]"],
                )
                continue

            p = by_pid[cpu]
            p.remaining -= 1
            t += 1
            quantum_left = (quantum_left or 0) - 1
            _append_gantt(gantt, cpu, t - 1, t)

            if p.remaining == 0:
                p.finish = t
                p.state = "terminated"
                done_pid = cpu
                cpu = None
                quantum_left = None
                completed += 1
                sim.emit(
                    "complete",
                    f"t={t}：{done_pid} 执行完毕，周转时间 {p.finish - p.arrival}",
                    snap(),  # type: ignore[arg-type]
                    [f"process:{done_pid}"],
                )
            elif quantum_left == 0:
                p.state = "ready"
                ready.append(cpu)
                ready_since[cpu] = t
                preempted = cpu
                cpu = None
                quantum_left = None
                sim.emit(
                    "preempt",
                    f"t={t}：{preempted} 时间片用完，让出 CPU（剩余 {p.remaining}）",
                    snap(),  # type: ignore[arg-type]
                    [f"process:{preempted}", "cpu"],
                )
            continue

        # ── 3. 非抢占：一次跑到底 ──
        pid = _pick(ready, algorithm, by_pid)
        ready.remove(pid)
        p = by_pid[pid]
        p.wait += t - ready_since.get(pid, p.arrival)
        if p.start is None:
            p.start = t
        p.state = "running"
        cpu = pid

        sim.emit(
            "dispatch",
            f"t={t}：调度 {pid}（到达 {p.arrival}，需运行 {p.burst}）",
            snap(),  # type: ignore[arg-type]
            [f"process:{pid}", "cpu"],
        )

        start = t
        t += p.remaining
        p.remaining = 0
        p.finish = t
        p.state = "terminated"
        _append_gantt(gantt, pid, start, t)
        cpu = None
        completed += 1

        sim.emit(
            "complete",
            f"t={t}：{pid} 执行完毕，周转时间 {p.finish - p.arrival}",
            snap(),  # type: ignore[arg-type]
            [f"process:{pid}"],
        )

    makespan = max((s.end for s in gantt), default=0)
    metrics = _metrics(ps, makespan)

    sim.emit(
        "done",
        f"{meta['label']}完成：平均等待 {metrics.avg_wait}，平均周转 {metrics.avg_turnaround}",
        snap(),  # type: ignore[arg-type]
        [],
    )

    return ScheduleRunResponse(
        slug=algorithm,
        label=meta["label"],
        description=meta["description"],
        steps=sim.steps,
        total_steps=len(sim.steps),
        metrics=metrics,
        quantum=quantum,
        truncated=sim.truncated,
    )


def compare(processes: list[ProcessSpec], quantum: int = 2) -> list[CompareEntry]:
    """同一组进程跑全部算法，用于横向对比。"""
    entries: list[CompareEntry] = []
    for slug, meta in ALGORITHMS.items():
        result = simulate(slug, processes, quantum)
        entries.append(
            CompareEntry(
                slug=slug,
                label=str(meta["label"]),
                metrics=result.metrics,
                gantt=result.steps[-1].state.gantt,
            )
        )
    return entries