"""值 → 可视化形态的推断器。运行在子进程里，只产出纯 dict。

设计原则：
1. **不认识的东西不猜**。推不出来就返回 None，前端降级成调用栈视图，
   而不是画一张似是而非的图。
2. **每一类都有硬上限**。用户可能写的是一百万个元素的列表，
   这里在转换阶段就截断，绝不让它进 JSON。
3. **输出必须能过 JSON**。NaN / inf / 自定义对象 / 循环引用都要在这里处理掉。

推断顺序（先命中先返回）由 infer() 决定，pick() 只负责在多个候选里挑一个。
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

MAX_ARRAY = 48
MAX_MATRIX_ROWS = 16
MAX_MATRIX_COLS = 16
MAX_GRAPH_NODES = 24
MAX_GRAPH_EDGES = 60
MAX_TREE_NODES = 40
MAX_TREE_DEPTH = 8
MAX_LIST_NODES = 20
MAX_TEXT = 48

SCALAR = (bool, int, float, str)


# ── 展示字符串（调用栈 / 变量面板用） ──────────────────────────
def display(value: Any, depth: int = 0) -> str:
    """把任意对象转成一行可读文本。所有出口都是 str，保证能序列化。"""
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, str):
        text = repr(value)
    elif isinstance(value, (int, float)):
        return _num(value)
    elif depth < 2 and isinstance(value, (list, tuple)):
        inside = ", ".join(display(item, depth + 1) for item in list(value)[:8])
        if len(value) > 8:
            inside += ", …"
        open_, close = ("[", "]") if isinstance(value, list) else ("(", ")")
        text = f"{open_}{inside}{close}"
    elif depth < 2 and isinstance(value, Mapping):
        inside = ", ".join(
            f"{display(k, depth + 1)}: {display(v, depth + 1)}" for k, v in list(value.items())[:6]
        )
        text = "{" + inside + ("…}" if len(value) > 6 else "}")
    elif callable(value):
        return f"<function {getattr(value, '__name__', 'callable')}>"
    elif isinstance(value, type):
        return f"<class {value.__name__}>"
    else:
        text = repr(value)
    return text if len(text) <= 90 else text[:89] + "…"


def _num(value: float) -> str:
    if isinstance(value, float) and not math.isfinite(value):
        return "inf" if value > 0 else "-inf" if value < 0 else "nan"
    return str(value)


def to_cell(value: Any) -> bool | int | float | str:
    """单元格只允许标量。对象退化成它的展示字符串。"""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return _num(value) if isinstance(value, float) and not math.isfinite(value) else value
    if isinstance(value, str):
        return value if len(value) <= MAX_TEXT else value[: MAX_TEXT - 1] + "…"
    return display(value)


def _scalar_seq(seq: Sequence[Any]) -> bool:
    return all(isinstance(item, SCALAR) or item is None for item in seq)


# ── 各形态的构造器 ────────────────────────────────────────────
def _as_array(seq: Sequence[Any]) -> dict[str, Any]:
    clipped = list(seq)[:MAX_ARRAY]
    return {"kind": "array", "items": [to_cell(item) for item in clipped]}


def _as_matrix(rows: Sequence[Sequence[Any]]) -> dict[str, Any]:
    clipped = list(rows)[:MAX_MATRIX_ROWS]
    width = min(max((len(row) for row in clipped), default=0), MAX_MATRIX_COLS)
    body = [
        [to_cell(item) for item in list(row)[:width]] + [""] * (width - min(len(row), width))
        for row in clipped
    ]
    truncated = len(rows) > MAX_MATRIX_ROWS or any(len(row) > MAX_MATRIX_COLS for row in clipped)
    return {"kind": "matrix", "rows": body, "truncated": truncated}


def _as_graph_from_adjacency(mapping: Mapping[Any, Any]) -> dict[str, Any] | None:
    """{A: [B, C]} 或 {A: {B: 4}} 两种邻接表写法都认。"""
    # 只有一个键的字典更像"表"而不是图，交给矩阵推断
    if len(mapping) < 2:
        return None

    nodes: dict[str, str] = {}
    edges: list[dict[str, Any]] = []

    def node_id(raw: Any) -> str:
        text = raw if isinstance(raw, str) else display(raw)
        nodes.setdefault(text, text)
        return text

    for key, targets in list(mapping.items())[:MAX_GRAPH_NODES]:
        source = node_id(key)
        if isinstance(targets, Mapping):
            pairs: list[tuple[Any, Any]] = list(targets.items())
        elif isinstance(targets, (list, tuple, set, frozenset)):
            pairs = [(item, None) for item in targets]
        else:
            return None

        for target, weight in pairs:
            if len(edges) >= MAX_GRAPH_EDGES:
                break
            edges.append(
                {
                    "source": source,
                    "target": node_id(target),
                    "weight": float(weight)
                    if isinstance(weight, (int, float)) and not isinstance(weight, bool)
                    else None,
                }
            )

    if not edges:
        return None
    return {
        "kind": "graph",
        "nodes": [{"id": key, "label": label} for key, label in nodes.items()],
        "edges": edges,
        "directed": True,
        "status": {},
        "distances": {},
        "parents": {},
        "frontier": [],
        "path": [],
        "tree": [],
    }


def _as_graph_from_edges(pairs: Sequence[Any]) -> dict[str, Any] | None:
    """[(A, B), (B, C, 4)] 这种边表。"""
    nodes: dict[str, str] = {}
    edges: list[dict[str, Any]] = []
    for item in list(pairs)[:MAX_GRAPH_EDGES]:
        if not isinstance(item, (list, tuple)) or len(item) < 2 or not _scalar_seq(item):
            return None
        source, target = display(item[0]), display(item[1])
        nodes.setdefault(source, source)
        nodes.setdefault(target, target)
        weight = item[2] if len(item) > 2 and isinstance(item[2], (int, float)) else None
        edges.append({"source": source, "target": target, "weight": weight})
    if not edges:
        return None
    return {
        "kind": "graph",
        "nodes": [{"id": key, "label": label} for key, label in nodes.items()],
        "edges": edges,
        "directed": True,
        "status": {},
        "distances": {},
        "parents": {},
        "frontier": [],
        "path": [],
        "tree": [],
    }


def _node_value(node: Any) -> Any:
    for attr in ("val", "value", "key", "data"):
        if hasattr(node, attr):
            return getattr(node, attr)
    return type(node).__name__


def _is_tree_node(value: Any) -> bool:
    return (
        not isinstance(value, SCALAR)
        and not isinstance(value, (list, tuple, Mapping))
        and (hasattr(value, "left") or hasattr(value, "right"))
    )


def _as_tree(root: Any) -> dict[str, Any] | None:
    nodes: list[dict[str, Any]] = []
    seen: set[int] = set()

    def walk(node: Any, path: str, depth: int) -> str | None:
        if node is None or depth > MAX_TREE_DEPTH or len(nodes) >= MAX_TREE_NODES:
            return None
        if id(node) in seen:
            return None
        seen.add(id(node))

        record = {"id": path, "value": to_cell(_node_value(node)), "left": None, "right": None}
        nodes.append(record)
        record["left"] = walk(getattr(node, "left", None), f"{path}.left", depth + 1)
        record["right"] = walk(getattr(node, "right", None), f"{path}.right", depth + 1)
        return path

    if walk(root, "root", 0) is None:
        return None
    return {"kind": "tree", "nodes": nodes, "root": "root", "layout": "inorder", "array": None}


def _is_list_node(value: Any) -> bool:
    return (
        not isinstance(value, SCALAR)
        and not isinstance(value, (list, tuple, Mapping))
        and hasattr(value, "next")
        and any(hasattr(value, attr) for attr in ("val", "value", "key", "data"))
    )


def _as_linked(head: Any) -> dict[str, Any] | None:
    nodes: list[dict[str, Any]] = []
    seen: set[int] = set()
    current = head
    index = 0
    while current is not None and index < MAX_LIST_NODES and id(current) not in seen:
        seen.add(id(current))
        nodes.append({"id": f"n{index + 1}", "value": to_cell(_node_value(current)), "next": None})
        nxt = getattr(current, "next", None)
        if nxt is not None and index + 1 < MAX_LIST_NODES:
            nodes[-1]["next"] = f"n{index + 2}"
        current = nxt
        index += 1
    if not nodes:
        return None
    return {"kind": "linked-list", "nodes": nodes, "head": "n1", "pointers": {}}


def infer(value: Any) -> dict[str, Any] | None:
    """把一个值转成可视化状态；认不出来就返回 None。"""
    if isinstance(value, Mapping):
        graph = _as_graph_from_adjacency(value)
        if graph is not None:
            return graph
        if value and all(isinstance(item, SCALAR) or item is None for item in value.values()):
            rows = [[display(key), to_cell(item)] for key, item in list(value.items())[:MAX_MATRIX_ROWS]]
            return {
                "kind": "matrix",
                "rows": rows,
                "row_labels": None,
                "col_labels": ["键", "值"],
                "truncated": len(value) > MAX_MATRIX_ROWS,
            }
        return None

    if isinstance(value, (list, tuple)):
        items = list(value)
        if not items:
            return None
        if _scalar_seq(items):
            return _as_array(items)
        if all(isinstance(row, (list, tuple)) and _scalar_seq(row) for row in items):
            return _as_matrix(items)  # type: ignore[arg-type]
        if all(isinstance(item, (list, tuple)) and len(item) >= 2 for item in items):
            return _as_graph_from_edges(items)
        return None

    if _is_tree_node(value):
        return _as_tree(value)
    if _is_list_node(value):
        return _as_linked(value)
    return None


def _size_of(state: dict[str, Any]) -> int:
    if state["kind"] == "array":
        return len(state["items"])
    if state["kind"] == "matrix":
        return len(state["rows"]) * max((len(row) for row in state["rows"]), default=1)
    if state["kind"] in ("tree", "linked-list"):
        return len(state["nodes"])
    if state["kind"] == "graph":
        return len(state["edges"])
    return 1


# 谁更"像主角"。数值大 = 更优先。
KIND_PRIORITY = {
    "array": 100,
    "matrix": 96,
    "graph": 92,
    "tree": 90,
    "linked-list": 86,
}


def pick(
    namespace: Mapping[str, Any],
    prefer: str | None = None,
    prefer_kind: str | None = None,
) -> tuple[str, dict[str, Any]] | None:
    """从一堆变量里挑一个最值得画的。

    prefer / prefer_kind 是上一步的选择：只要它还在、还能画，就继续画它。
    没有这条"粘性"，函数一换帧画面就会在数组和图之间跳，
    看起来像出了 bug。
    """
    if prefer and prefer in namespace:
        kept = infer(namespace[prefer])
        if kept is not None:
            return prefer, kept

    candidates: list[tuple[int, str, dict[str, Any]]] = []
    for name, value in namespace.items():
        if name.startswith("_") or callable(value) or isinstance(value, type):
            continue
        state = infer(value)
        if state is None:
            continue
        score = KIND_PRIORITY.get(state["kind"], 0) * 1000 + min(_size_of(state), 200)
        candidates.append((score, name, state))

    if not candidates:
        return None

    # 上一个被画的变量没了：优先换一个同形态的，别让画面从数组跳到图
    if prefer_kind:
        same = [item for item in candidates if item[2]["kind"] == prefer_kind]
        if same:
            candidates = same

    # 同分时按名字排序，保证同一份代码每次跑出来的图一样
    best = max(candidates, key=lambda item: (item[0], -len(item[1])))
    return best[1], best[2]


def changed_highlights(
    previous: dict[str, Any] | None, current: dict[str, Any]
) -> list[dict[str, str]]:
    """和上一步比，哪些格子变了。没有作者埋点，这是唯一能自动得到的语义。

    - 两格互换 → swap（排序里最常见）
    - 其它变化 → active（写入）
    """
    if previous is None:
        return []

    if previous.get("kind") == "array" and current.get("kind") == "array":
        before, after = previous["items"], current["items"]
        if len(before) != len(after):
            return []
        diff = [index for index in range(len(after)) if before[index] != after[index]]
        if len(diff) == 2:
            first, second = diff
            if before[first] == after[second] and before[second] == after[first]:
                return [
                    {"target": f"array[{first}]", "kind": "swap"},
                    {"target": f"array[{second}]", "kind": "swap"},
                ]
        return [{"target": f"array[{index}]", "kind": "active"} for index in diff]

    if previous.get("kind") == "matrix" and current.get("kind") == "matrix":
        before, after = previous["rows"], current["rows"]
        highlights: list[dict[str, str]] = []
        for row in range(min(len(before), len(after))):
            if len(before[row]) != len(after[row]):
                continue
            for col in range(len(after[row])):
                if before[row][col] != after[row][col]:
                    highlights.append({"target": f"matrix[{row}][{col}]", "kind": "active"})
        return highlights[:24]

    return []
