"""在子进程里逐行录制用户代码。

和函数实验室的 recorder 是同一套机制（sys.settrace + 帧快照），区别有三点：

1. **可中断**：函数实验室的演示代码是仓库里的，超步数只要停止记录；
   用户代码会写 `while True`，必须真的把执行打断，否则请求永远不返回。
   中断用 BaseException 子类，避免被用户自己的 `except Exception` 吞掉。
2. **结构化**：除了给变量面板用的字符串，还要把"最值得画的那个值"
   转成可视化状态（见 values.py）。
3. **捕获输出**：用户会 print，这些内容不能打到服务器日志里，
   要收进每一步的快照。

约束（与函数实验室一致）：只追踪 <playground> 这个文件名的帧，
不追踪标准库、也不追踪我们自己。
"""

from __future__ import annotations

import builtins
import inspect
import linecache
import math
import sys
import time
from collections.abc import Callable
from types import FrameType
from typing import Any

from app.playground import hints, tracer, values

FILENAME = "<playground>"
MODULE = "<module>"

MAX_DEPTH = 50
MAX_OUTPUT_LINES = 200
MAX_OUTPUT_LINE_CHARS = 240
MAX_SOURCE_LINE = 120

# 没有调用语句时，拿哪一列数据去喂入口函数
AUTO_CALL_DATA = [5, 2, 9, 1, 5, 6]
# 只认这几个参数名，避免把 `def helper(x)` 这种也当成入口
AUTO_CALL_PARAMS = {"items", "arr", "array", "data", "xs", "nums", "values"}

# 允许 import 的模块。放的是"本科生写算法会用到的"，
# 不放 os / sys / socket / subprocess / importlib —— 原因见 runner.py 的说明。
ALLOWED_MODULES = {
    "math",
    "cmath",
    "random",
    "collections",
    "heapq",
    "bisect",
    "itertools",
    "functools",
    "string",
    "copy",
    "statistics",
    "decimal",
    "fractions",
    "typing",
    "dataclasses",
    "enum",
    "re",
}

SAFE_BUILTINS = {
    "abs", "all", "any", "ascii", "bin", "bool", "bytearray", "bytes", "callable",
    "chr", "classmethod", "complex", "dict", "divmod", "enumerate", "filter", "float",
    "format", "frozenset", "getattr", "hasattr", "hash", "hex", "id", "int",
    "isinstance", "issubclass", "iter", "len", "list", "map", "max", "min", "next",
    "object", "oct", "ord", "pow", "print", "property", "range", "repr", "reversed",
    "round", "set", "setattr", "slice", "sorted", "staticmethod", "str", "sum",
    "super", "tuple", "type", "zip", "True", "False", "None", "Exception",
    "ValueError", "TypeError", "KeyError", "IndexError", "ZeroDivisionError",
    "StopIteration", "RuntimeError", "NotImplementedError", "AssertionError",
    "AttributeError", "ArithmeticError", "LookupError", "NameError",
    "KeyboardInterrupt", "SystemExit", "OverflowError", "MemoryError",
    "classmethod", "NotImplemented", "Ellipsis", "__build_class__",
}

# 高亮语义：前端只认这几种（见 types/step.ts 的 HighlightKind）
HIGHLIGHT_KINDS = {"active", "compare", "swap", "pivot", "sorted", "muted", "path"}


class _Abort(BaseException):
    """中断执行。故意继承 BaseException：用户的 `except Exception` 拦不住它。"""


class _BudgetExceeded(_Abort):
    pass


class _DeadlineExceeded(_Abort):
    pass


class _DepthExceeded(_Abort):
    """调用栈太深。和"步数用尽"不同：这是用户代码本身的问题，要报错。"""


class _Output:
    """收集 print 的内容。按行切，行数有上限。"""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self._tail = ""
        self.dropped = 0

    def write(self, text: str) -> int:
        if not isinstance(text, str):
            text = str(text)
        self._tail += text
        while "\n" in self._tail:
            line, self._tail = self._tail.split("\n", 1)
            self._append(line)
        return len(text)

    def flush(self) -> None:
        return None

    def isatty(self) -> bool:
        return False

    def _append(self, line: str) -> None:
        if len(self.lines) >= MAX_OUTPUT_LINES:
            self.dropped += 1
            return
        self.lines.append(line[:MAX_OUTPUT_LINE_CHARS])

    def snapshot(self) -> list[str]:
        # 还没换行的半行也带出去，否则 print(..., end="") 永远看不到
        lines = list(self.lines)
        if self._tail:
            lines.append(self._tail[:MAX_OUTPUT_LINE_CHARS])
        return lines


def _restricted_import(name: str, globals_: Any = None, locals_: Any = None, fromlist: Any = (), level: int = 0):  # noqa: ANN201
    root = name.split(".")[0]
    if root not in ALLOWED_MODULES:
        raise ImportError(f"自定义代码区不允许 import {root!r}（可用：{', '.join(sorted(ALLOWED_MODULES))}）")
    return builtins.__import__(name, globals_, locals_, fromlist, level)


def _safe_builtins() -> dict[str, Any]:
    table: dict[str, Any] = {}
    for name in SAFE_BUILTINS:
        if hasattr(builtins, name):
            table[name] = getattr(builtins, name)
    table["__import__"] = _restricted_import
    return table


class Recorder:
    def __init__(self, source: str, max_steps: int, deadline: float) -> None:
        self.source_lines = source.splitlines()
        self.max_steps = max(1, max_steps)
        self.deadline = deadline

        self.steps: list[dict[str, Any]] = []
        self.truncated = False
        self.error: dict[str, Any] | None = None
        self.finished = False

        self.output = _Output()
        self._frames: list[dict[str, Any]] = []
        self._ids: dict[FrameType, str] = {}
        self._prev_locals: dict[str, dict[str, str]] = {}
        self._pending_pop: str | None = None
        self._module_frame: FrameType | None = None
        self._counter = 0
        self._events = 0

        self._shown: tuple[str | None, Any] | None = None
        self._marks: list[dict[str, str]] = []
        self._prefer_name: str | None = None
        self._prefer_state: dict[str, Any] | None = None
        self._prefer_owner: str | None = None
        self._hints: dict[str, str] = {}
        self.auto_call: str | None = None
        self._invoked = False

    # ── 用户 API ────────────────────────────────────────────
    def show(self, value: Any, name: str | None = None, as_: str | None = None) -> None:
        """把某个值钉在舞台上：之后每一帧都画它，直到再次 show()。"""
        if as_ is not None and as_ not in ("array", "matrix", "graph", "tree", "linked-list"):
            raise ValueError(f"show(as_=...) 只支持 array / matrix / graph / tree / linked-list，收到 {as_!r}")
        self._shown = (name, _Forced(value, as_))

    def mark(self, *targets: Any, kind: str = "compare") -> None:
        """给这一步加语义高亮。mark(2, kind="pivot") → array[2]。"""
        if kind not in HIGHLIGHT_KINDS:
            raise ValueError(f"mark(kind=...) 不支持 {kind!r}")
        for target in targets:
            if isinstance(target, int) and not isinstance(target, bool):
                self._marks.append({"target": f"array[{target}]", "kind": kind})
            elif isinstance(target, str):
                self._marks.append({"target": target, "kind": kind})
            else:
                raise ValueError("mark() 的目标只能是下标（int）或 'node:x' / 'edge:A-B' 形式的字符串")

    # ── 快照 ────────────────────────────────────────────────
    def _refresh_module(self) -> None:
        """`global x` 的赋值发生在函数里，模块帧要重新读才看得到。"""
        if self._module_frame is None:
            return
        module = next((f for f in self._frames if f["function"] == MODULE), None)
        if module is None:
            return
        module["locals"] = self._locals_of(self._module_frame)
        module["line"] = self._module_frame.f_lineno or module["line"]

    def _locals_of(self, frame: FrameType) -> dict[str, str]:
        return {
            name: values.display(value)
            for name, value in frame.f_locals.items()
            # 双下划线是内部名；show/mark 是我们注入的 API，不是用户的变量
            if not name.startswith("__") and name not in ("show", "mark")
        }

    def _globals_view(self) -> dict[str, str]:
        module = next((f for f in self._frames if f["function"] == MODULE), None)
        if module is not None:
            return dict(module["locals"])
        # 模块帧已经出栈（自动调用、或脚本跑完之后）：直接读活的帧
        if self._module_frame is not None:
            return {
                name: values.display(value)
                for name, value in self._module_frame.f_locals.items()
                if not name.startswith("__") and name not in ("show", "mark", "Tracer", "trace")
            }
        return {}

    def _namespace(self, frame: FrameType | None) -> dict[str, Any]:
        """推断用的命名空间：模块全局 + 当前帧局部（局部覆盖全局）。"""
        merged: dict[str, Any] = {}
        for name, value in (self._module_frame.f_globals.items() if self._module_frame else []):
            merged[name] = value
        if self._module_frame is not None:
            merged.update(self._module_frame.f_locals)
        if frame is not None and frame is not self._module_frame:
            merged.update(frame.f_locals)
        return merged

    def _views(self, frame: FrameType | None) -> list[tuple[str, dict[str, Any]]]:
        """这一步全部值得画的东西，第一个是主舞台。"""
        if self._shown is not None:
            label, forced = self._shown
            state = forced.state()
            return [(label or "值", state)] if state is not None else []

        namespace = self._namespace(frame)
        ranked = values.rank(namespace, self._hints, self._prefer_name)
        if ranked:
            self._prefer_name = ranked[0][0]
        return ranked

    def _push(
        self,
        event: str,
        code_line: int,
        frame_id: str | None,
        description: str,
        changed: list[str],
        frame: FrameType | None,
    ) -> None:
        if len(self.steps) >= self.max_steps:
            self.truncated = True
            raise _BudgetExceeded()

        views = self._views(frame)
        name, viz = views[0] if views else (None, None)

        highlights: list[dict[str, str]] = []
        if viz is not None:
            if name == self._prefer_owner:
                highlights = values.changed_highlights(self._prefer_state, viz)
            self._prefer_state = viz
            self._prefer_owner = name
        else:
            self._prefer_state = None
            self._prefer_owner = None
        highlights.extend(self._marks)
        self._marks = []

        # 粘贴进来的算法代码带着 trace.* 埋点：把它们换成真正的语义高亮
        traced, span = tracer.take_all()
        highlights.extend(traced)
        if span is not None and views and views[0][1].get("kind") == "array":
            views[0] = (views[0][0], {**views[0][1], "span": [span[0], span[1]]})
            if name == views[0][0]:
                viz = views[0][1]

        self.steps.append(
            {
                "step": len(self.steps) + 1,
                "event": event,
                "code_line": max(1, min(code_line, max(len(self.source_lines), 1))),
                "frame_id": frame_id,
                "description": description[:200],
                "frames": [dict(item, locals=dict(item["locals"])) for item in self._frames],
                "globals": self._globals_view(),
                "viz": viz,
                "viz_name": name,
                "views": [
                    {"name": view_name, "state": state, "role": "main" if index == 0 else "extra"}
                    for index, (view_name, state) in enumerate(views)
                ],
                "highlights": highlights,
                "output": self.output.snapshot(),
                "changed": changed,
            }
        )

    # ── settrace 回调 ───────────────────────────────────────
    def tracer(self, frame: FrameType, event: str, arg: Any):  # noqa: ANN201
        if frame.f_code.co_filename != FILENAME:
            return None

        self._events += 1
        if not (self._events & 15) and time.monotonic() > self.deadline:
            raise _DeadlineExceeded()

        try:
            if event == "call":
                self._on_call(frame)
            elif event == "line":
                self._on_line(frame)
            elif event == "return":
                self._on_return(frame, arg)
        except _Abort:
            raise
        return self.tracer

    def _flush_pending(self) -> None:
        if self._pending_pop is None:
            return
        self._frames = [item for item in self._frames if item["id"] != self._pending_pop]
        self._pending_pop = None

    def _new_frame(self, frame: FrameType) -> dict[str, Any]:
        self._counter += 1
        frame_id = f"f{self._counter}"
        self._ids[frame] = frame_id
        line = frame.f_lineno or 1
        snapshot = self._locals_of(frame)
        created = {
            "id": frame_id,
            "function": frame.f_code.co_name,
            "line": line,
            "locals": snapshot,
            "returned": None,
            "status": "running",
        }
        self._frames.append(created)
        self._prev_locals[frame_id] = snapshot
        return created

    def _on_call(self, frame: FrameType) -> None:
        if frame.f_code.co_name != MODULE:
            self._invoked = True
        if len(self._frames) >= MAX_DEPTH:
            self.truncated = True
            raise _DepthExceeded()

        self._flush_pending()
        created = self._new_frame(frame)

        if created["function"] == MODULE:
            self._module_frame = frame
            self._push("call", created["line"], created["id"], "开始执行脚本", [], frame)
            return

        args = ", ".join(f"{name}={created['locals'][name]}" for name in frame.f_code.co_varnames if name in created["locals"])
        call_text = f"调用 {created['function']}({args})" if args else f"调用 {created['function']}()"
        self._push("call", created["line"], created["id"], call_text, list(created["locals"]), frame)

    def _on_line(self, frame: FrameType) -> None:
        self._flush_pending()

        frame_id = self._ids.get(frame)
        target = next((item for item in self._frames if item["id"] == frame_id), None)
        if target is None:
            target = self._new_frame(frame)
            frame_id = target["id"]

        line = frame.f_lineno or 1
        snapshot = self._locals_of(frame)
        previous = self._prev_locals.get(frame_id or "", {})
        changed = [name for name, value in snapshot.items() if previous.get(name) != value]
        changed.extend(name for name in previous if name not in snapshot)

        target["line"] = line
        target["locals"] = snapshot
        self._prev_locals[frame_id or ""] = snapshot
        if target["function"] == MODULE:
            self._module_frame = frame

        text = self.source_lines[line - 1].strip() if 1 <= line <= len(self.source_lines) else ""
        description = f"第 {line} 行：{text[:MAX_SOURCE_LINE]}" if text else f"第 {line} 行"
        self._push("line", line, frame_id, description, changed, frame)

    def _on_return(self, frame: FrameType, value: Any) -> None:
        self._flush_pending()

        frame_id = self._ids.get(frame)
        target = next((item for item in self._frames if item["id"] == frame_id), None)
        if target is None:
            return

        target["line"] = frame.f_lineno or target["line"]
        target["status"] = "returned"
        target["returned"] = values.display(value)

        snapshot = self._locals_of(frame)
        changed = [name for name, val in snapshot.items() if self._prev_locals.get(frame_id or "", {}).get(name) != val]
        target["locals"] = snapshot
        self._prev_locals[frame_id or ""] = snapshot
        if target["function"] == MODULE:
            self._module_frame = frame

        description = (
            "脚本执行完毕"
            if target["function"] == MODULE
            else f"{target['function']} 返回 {target['returned']}"
        )
        self._push("return", target["line"], frame_id, description, changed, frame)
        # 返回值要先停留一帧，UI 才有机会显示它
        self._pending_pop = frame_id

    # ── 入口 ────────────────────────────────────────────────
    def _syntax_error(self, exc: SyntaxError) -> dict[str, Any]:
        line = exc.lineno or 1
        return {
            "type": "SyntaxError",
            "message": str(exc.msg if hasattr(exc, "msg") else exc),
            "line": line,
            "detail": self.source_lines[line - 1] if 1 <= line <= len(self.source_lines) else None,
        }

    def run(self) -> None:
        tracer.reset()
        linecache.cache[FILENAME] = (
            sum(len(line) + 1 for line in self.source_lines),
            None,
            [line + "\n" for line in self.source_lines],
            FILENAME,
        )

        try:
            code = compile("\n".join(self.source_lines) + "\n", FILENAME, "exec")
        except SyntaxError as exc:
            self.error = self._syntax_error(exc)
            self._finish_with_error()
            return

        # 跑之前先读一遍源码：deque / append+pop / set.add 这些操作语义
        # 比"值长什么样"更能说明这是什么结构（见 hints.py）
        self._hints = hints.analyze("\n".join(self.source_lines) + "\n")

        namespace: dict[str, Any] = {
            "__name__": "__main__",
            "__builtins__": _safe_builtins(),
            "show": self.show,
            "mark": self.mark,
            # 粘贴算法页源码时需要它们：Tracer 是那种写法里的类型注解，
            # trace 是模块级的默认实例（有些代码不通过参数拿 tracer）
            "Tracer": tracer.Tracer,
            "trace": tracer.Tracer(),
        }

        previous_trace = sys.gettrace()
        sys.settrace(self.tracer)
        # print 走这里；它不能落到服务器日志里
        previous_stdout = sys.stdout
        sys.stdout = self.output  # type: ignore[assignment]
        try:
            exec(code, namespace)  # noqa: S102 - 在隔离子进程里执行，见 runner.py
            # 粘贴的算法源码通常只有定义、没有调用：自动拿一列数据喂一次，
            # 否则用户会看到"运行了，但什么都没发生"
            self._auto_invoke(namespace)
        except _BudgetExceeded:
            self.truncated = True
        except _DepthExceeded:
            self.truncated = True
            line = self.steps[-1]["code_line"] if self.steps else None
            self.error = {
                "type": "RecursionError",
                "message": f"调用层数超过 {MAX_DEPTH} 层，已中止（递归没有出口？）",
                "line": line,
                "detail": None,
            }
        except _DeadlineExceeded:
            self.truncated = True
            self.error = {
                "type": "Timeout",
                "message": "执行超时，已中止（可能是死循环或规模太大）",
                "line": None,
                "detail": None,
            }
        except BaseException as exc:  # noqa: BLE001 - 用户代码的任何异常都要变成可读步骤
            self.error = self._runtime_error(exc)
        finally:
            sys.stdout = previous_stdout
            sys.settrace(previous_trace)
            self._flush_pending()

        if self.error is not None:
            self._finish_with_error()
        else:
            self._finish_ok()

    def _pick_entry(self, namespace: dict[str, Any]) -> tuple[Any, bool, str] | None:
        """找"看起来是算法入口"的函数：第一个参数叫 items/arr/xs…，最多再带一个 trace。"""
        best: tuple[Any, bool, str] | None = None
        for _name, value in namespace.items():
            if not callable(value) or isinstance(value, type):
                continue
            code_obj = getattr(value, "__code__", None)
            if code_obj is None or code_obj.co_filename != FILENAME:
                continue
            try:
                params = list(inspect.signature(value).parameters.values())
            except (TypeError, ValueError):
                continue
            if not params or params[0].name not in AUTO_CALL_PARAMS:
                continue
            if any(param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD) for param in params):
                continue
            if len(params) == 1:
                best = (value, False, params[0].name)
            elif len(params) == 2 and params[1].name in ("trace", "tracer"):
                best = (value, True, params[0].name)
        return best

    def _auto_invoke(self, namespace: dict[str, Any]) -> None:
        if self._invoked or self.error is not None:
            return
        entry = self._pick_entry(namespace)
        if entry is None:
            return

        function, wants_tracer, data_name = entry
        data = list(AUTO_CALL_DATA)
        # 把喂进去的那列数据绑到模块命名空间：不然它只是某个函数的局部变量，
        # 调用结束后舞台上就空了——用户看不到"最后排成什么样"
        namespace[data_name] = data
        args: list[Any] = [data]
        if wants_tracer:
            args.append(tracer.Tracer())

        self.auto_call = f"{function.__name__}({values.display(data)})"
        try:
            function(*args)
        except _Abort:
            raise
        except BaseException as exc:  # noqa: BLE001 - 自动调用失败也要变成可读错误
            self.error = self._runtime_error(exc)
            self.error["message"] = f"自动调用 {function.__name__}(...) 失败：{self.error['message']}"

    def _runtime_error(self, exc: BaseException) -> dict[str, Any]:
        line: int | None = None
        detail: str | None = None
        if isinstance(exc, SyntaxError) and getattr(exc, "lineno", None):
            line = exc.lineno
        else:
            # 从最内层的 traceback 里找到属于用户文件的那一帧
            tb = exc.__traceback__
            while tb is not None:
                if tb.tb_frame.f_code.co_filename == FILENAME:
                    line = tb.tb_lineno
                tb = tb.tb_next
        if line is not None and 1 <= line <= len(self.source_lines):
            detail = self.source_lines[line - 1].strip()[:MAX_SOURCE_LINE]
        message = str(exc) or type(exc).__name__
        return {"type": type(exc).__name__, "message": message[:300], "line": line, "detail": detail}

    def _finish_ok(self) -> None:
        try:
            self._push(
                "done",
                self.steps[-1]["code_line"] if self.steps else 1,
                None,
                "执行结束",
                [],
                None,
            )
        except _Abort:
            # 预算刚好在最后一步用尽：保留已录到的帧，不再追加
            self.truncated = True
        self.finished = True

    def _finish_with_error(self) -> None:
        error = self.error or {"type": "Error", "message": "执行中断", "line": None, "detail": None}
        line = error.get("line") or (self.steps[-1]["code_line"] if self.steps else 1)
        try:
            self._push(
                "error",
                line,
                None,
                f"第 {line} 行出错：{error['type']}",
                [],
                None,
            )
        except _Abort:
            # 预算刚好用尽：不再追加步骤，错误信息仍然会返回给前端
            self.truncated = True
        self.finished = True


class _Forced:
    """show(x, as_="graph") 的包装：指定形态时不信推断器。"""

    def __init__(self, value: Any, as_: str | None) -> None:
        self.value = value
        self.as_ = as_

    def state(self) -> dict[str, Any] | None:
        if self.as_ is None:
            return values.infer(self.value)
        if self.as_ == "array" and isinstance(self.value, (list, tuple)):
            return values.infer(list(self.value))
        if self.as_ == "matrix" and isinstance(self.value, (list, tuple)):
            return values.infer([list(row) for row in self.value])
        if self.as_ == "graph" and isinstance(self.value, (dict, list, tuple)):
            return values.infer(self.value)
        if self.as_ == "tree":
            return values.infer(self.value)
        if self.as_ == "linked-list":
            return values.infer(self.value)
        return values.infer(self.value)


def record(source: str, max_steps: int, timeout_ms: int) -> dict[str, Any]:
    """跑一遍用户代码，返回可以直接 JSON 化的结果。"""
    started = time.monotonic()
    deadline = started + max(0.05, timeout_ms / 1000.0)

    recorder = Recorder(source, max_steps, deadline)
    recorder.run()

    steps = recorder.steps
    if not steps:
        # 理论上不会发生（至少会有 done 帧），兜底避免返回空序列
        steps = [
            {
                "step": 1,
                "event": "done",
                "code_line": 1,
                "frame_id": None,
                "description": "没有可执行的内容",
                "frames": [],
                "globals": {},
                "viz": None,
                "viz_name": None,
                "views": [],
                "highlights": [],
                "output": recorder.output.snapshot(),
                "changed": [],
            }
        ]

    return {
        "code_lines": recorder.source_lines,
        "steps": steps,
        "total_steps": len(steps),
        "truncated": recorder.truncated,
        "output": recorder.output.snapshot(),
        "error": recorder.error,
        "auto_call": recorder.auto_call,
        "duration_ms": round((time.monotonic() - started) * 1000, 2),
        "limits": {"max_steps": max_steps, "timeout_ms": timeout_ms},
    }
