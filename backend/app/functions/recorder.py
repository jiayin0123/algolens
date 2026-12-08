"""函数执行记录器：用 sys.settrace 生成步骤序列。

为什么用 settrace 而不是手写埋点：
    演示代码可以保持教科书原样（学生要读的就是那段代码），
    而"调用 / 行 / 返回"这三类事实 Python 解释器本来就会报告，
    不需要也不应该在代码里插 trace.xxx()。

三个关键约定：
1. 只追踪演示代码自己的帧（靠 co_filename 过滤），否则会把我们自己也算进去。
2. return 时帧**先停留一帧**再移除——否则返回值一闪而过，看不见。
3. 帧 id 单调递增，不复用（递归时同名帧必须能区分）。
"""

from __future__ import annotations

import linecache
import sys
from types import FrameType
from typing import Any

from app.functions.demos import Demo
from app.schemas.function_step import (
    Frame,
    FunctionState,
    FunctionRunResponse,
    FunctionStep,
)

FILENAME = "<function-demo>"
MODULE = "<module>"

MAX_STEPS = 2000
MAX_DEPTH = 50
MAX_VALUE_LEN = 40


def _display(value: Any) -> str:
    """把任意 Python 对象转成适合展示的字符串。

    只允许字符串出去：frame.f_locals 里可能是函数、模块、类实例，
    直接 JSON 序列化会炸。
    """
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, str):
        text = repr(value)
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, list):
        text = "[" + ", ".join(_display(item) for item in value) + "]"
    elif isinstance(value, tuple):
        text = "(" + ", ".join(_display(item) for item in value) + ")"
    elif isinstance(value, dict):
        text = "{" + ", ".join(f"{k!r}: {_display(v)}" for k, v in value.items()) + "}"
    elif callable(value):
        name = getattr(value, "__name__", "callable")
        return f"<function {name}>"
    elif isinstance(value, type):
        return f"<class {value.__name__}>"
    else:
        text = repr(value)

    if len(text) > MAX_VALUE_LEN:
        text = text[: MAX_VALUE_LEN - 1] + "…"
    return text


def _visible_locals(frame: FrameType) -> dict[str, str]:
    """取这一帧的变量快照，过滤掉双下划线内部名。"""
    return {
        name: _display(value)
        for name, value in frame.f_locals.items()
        if not name.startswith("__")
    }


def _diff(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """找出这一步变化了的变量名。"""
    changed = [name for name, value in after.items() if before.get(name) != value]
    changed.extend(name for name in before if name not in after)
    return changed


def _call_args(locals_snapshot: dict[str, str], names: tuple[str, ...]) -> str:
    """把绑定好的参数拼成 name=value 的形式。"""
    parts = [f"{name}={locals_snapshot[name]}" for name in names if name in locals_snapshot]
    return ", ".join(parts)


class _Recorder:
    def __init__(self, source: str, filename: str = FILENAME) -> None:
        self.filename = filename
        self.source_lines = source.splitlines()

        self.frames: list[Frame] = []
        self.steps: list[FunctionStep] = []
        self.globals: dict[str, str] = {}

        self._ids: dict[FrameType, str] = {}
        self._frame_objects: dict[str, FrameType] = {}
        self._prev: dict[str, dict[str, str]] = {}
        self._counter = 0
        self._pending_pop: str | None = None
        self._module_frame: FrameType | None = None

        self.truncated = False
        self.error: str | None = None

    # ── 内部工具 ────────────────────────────────────────────
    def _state(self) -> FunctionState:
        # 全局变量可能在函数内部被改动（`global x` 语句），所以每次快照都要
        # 从活的模块帧重新读一遍。否则模块帧会一直显示进入函数前的旧值，
        # 「赋值打到了哪一层」这个关键差异就看不见了。
        if self._module_frame is not None:
            module = next((f for f in self.frames if f.function == MODULE), None)
            if module is not None:
                module.locals = _visible_locals(self._module_frame)
                self.globals = dict(module.locals)

        # 模块帧还在时用它当全局；已经弹出就沿用最后一次快照
        module = next((f for f in self.frames if f.function == MODULE), None)
        globals_snapshot = dict(module.locals) if module else dict(self.globals)
        return FunctionState(
            frames=[frame.model_copy() for frame in self.frames],
            globals=globals_snapshot,
        )

    def _flush_pending(self) -> None:
        """把上一帧 return 时挂起的移除动作执行掉。"""
        if self._pending_pop is None:
            return
        self.frames = [f for f in self.frames if f.id != self._pending_pop]
        self._pending_pop = None

    def _push(
        self,
        event: str,
        code_line: int,
        frame_id: str | None,
        description: str,
        changed: list[str],
    ) -> None:
        if self.truncated:
            return
        if len(self.steps) >= MAX_STEPS:
            self.truncated = True
            return
        self.steps.append(
            FunctionStep(
                step=len(self.steps) + 1,
                event=event,  # type: ignore[arg-type]
                code_line=max(1, min(code_line, max(len(self.source_lines), 1))),
                frame_id=frame_id,
                description=description[:200],
                state=self._state(),
                changed=changed,
            )
        )

    def _line_text(self, line: int) -> str:
        if 1 <= line <= len(self.source_lines):
            return self.source_lines[line - 1].strip()
        return ""

    def _new_frame(self, frame: FrameType) -> Frame:
        self._counter += 1
        frame_id = f"f{self._counter}"
        self._ids[frame] = frame_id
        self._frame_objects[frame_id] = frame

        line = frame.f_lineno or 1
        snapshot = _visible_locals(frame)
        created = Frame(
            id=frame_id,
            function=frame.f_code.co_name,
            line=line,
            locals=snapshot,
        )
        self.frames.append(created)
        self._prev[frame_id] = snapshot
        return created

    def _find(self, frame_id: str) -> Frame | None:
        return next((f for f in self.frames if f.id == frame_id), None)

    # ── settrace 回调 ───────────────────────────────────────
    def tracer(self, frame: FrameType, event: str, arg: Any):  # noqa: ANN201
        # 只关心演示代码自己的帧
        if frame.f_code.co_filename != self.filename:
            return None

        if event == "call":
            self._on_call(frame)
        elif event == "line":
            self._on_line(frame)
        elif event == "return":
            self._on_return(frame, arg)

        return self.tracer

    def _on_call(self, frame: FrameType) -> None:
        if len(self.frames) >= MAX_DEPTH:
            self.truncated = True
            return

        self._flush_pending()
        created = self._new_frame(frame)

        if created.function == MODULE:
            # 记住模块帧，之后每次快照都要从它重新读全局变量
            self._module_frame = frame
            self._push("call", created.line, created.id, "开始执行脚本，模块级的帧入栈", [])
            return

        args = _call_args(created.locals, frame.f_code.co_varnames)
        call_text = f"调用 {created.function}({args})" if args else f"调用 {created.function}()"
        self._push(
            "call",
            created.line,
            created.id,
            f"{call_text}，新帧压入栈顶",
            list(created.locals.keys()),
        )

    def _on_line(self, frame: FrameType) -> None:
        self._flush_pending()

        frame_id = self._ids.get(frame)
        if frame_id is None:
            # 理论上不会发生；保险起见补一个
            created = self._new_frame(frame)
            frame_id = created.id

        target = self._find(frame_id)
        if target is None:
            return

        line = frame.f_lineno or 1
        snapshot = _visible_locals(frame)
        changed = _diff(self._prev.get(frame_id, {}), snapshot)

        target.line = line
        target.locals = snapshot
        self._prev[frame_id] = snapshot

        if target.function == MODULE:
            self.globals = dict(snapshot)

        text = self._line_text(line)
        self._push("line", line, frame_id, f"第 {line} 行：{text}" if text else f"第 {line} 行", changed)

    def _on_return(self, frame: FrameType, value: Any) -> None:
        self._flush_pending()

        frame_id = self._ids.get(frame)
        if frame_id is None:
            return

        target = self._find(frame_id)
        if target is None:
            return

        target.line = frame.f_lineno or target.line
        target.status = "returned"
        target.returned = _display(value)

        snapshot = _visible_locals(frame)
        # 关键：return 时也可能有新变量出现（比如 result = greet(...) 的赋值）
        changed = _diff(self._prev.get(frame_id, {}), snapshot)
        target.locals = snapshot
        self._prev[frame_id] = snapshot

        if target.function == MODULE:
            self.globals = dict(snapshot)
            description = "脚本执行完毕，模块帧出栈"
        else:
            description = f"{target.function} 返回 {target.returned}，该帧即将出栈"

        self._push("return", target.line, frame_id, description, changed)
        # 关键：不在这一步移除，让 UI 有机会显示返回值
        self._pending_pop = frame_id

    # ── 入口 ────────────────────────────────────────────────
    def run(self) -> None:
        linecache.cache[self.filename] = (
            len("\n".join(self.source_lines)),
            None,
            [line + "\n" for line in self.source_lines],
            self.filename,
        )
        code = compile("\n".join(self.source_lines) + "\n", self.filename, "exec")
        namespace: dict[str, Any] = {}

        previous = sys.gettrace()
        sys.settrace(self.tracer)
        try:
            exec(code, namespace)  # noqa: S102 - 只执行仓库内预置的演示代码
        except Exception as exc:  # noqa: BLE001 - 演示脚本出错要变成可读步骤
            self.error = f"{type(exc).__name__}: {exc}"
        finally:
            sys.settrace(previous)

        self._flush_pending()
        if self.error:
            self._push(
                "done",
                self.steps[-1].code_line if self.steps else 1,
                None,
                f"执行中断：{self.error}",
                [],
            )
        else:
            self._push("done", self.steps[-1].code_line if self.steps else 1, None, "执行结束", [])


def record(demo: Demo) -> FunctionRunResponse:
    """跑一遍演示代码，返回完整步骤序列。"""
    recorder = _Recorder(demo.source)
    recorder.run()

    if not recorder.steps:
        raise RuntimeError(f"演示 {demo.slug} 没有产生任何步骤")

    return FunctionRunResponse(
        slug=demo.slug,
        title=demo.title,
        code_lines=recorder.source_lines,
        steps=recorder.steps,
        total_steps=len(recorder.steps),
    )