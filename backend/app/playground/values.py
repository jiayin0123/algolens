"""值 → 可视化形态的推断器。运行在子进程里，只产出纯 dict。

设计原则：
1. **不认识的东西不猜**。推不出来就返回 None，前端降级成调用栈视图，
   而不是画一张似是而非的图。
2. **每一类都有硬上限**。用户可能写的是一百万个元素的列表，
   这里在转换阶段就截断，绝不让它进 JSON。
3. **输出必须能过 JSON**。NaN / inf / 自定义对象 / 循环引用都要在这里处理掉。

判定的优先级（重要）：
    静态线索（ast 看出来的操作语义，比如 deque / append+pop / set.add）
    > 运行时类型（deque 就是队列，set 就是集合）
    > 值形状（看起来像什么）

只看值形状必然出错：`[1, 2, 3]` 可能是数组、栈底、队列、集合，长得一模一样。
所以 recorder 会先扫一遍源码，把"这个变量被怎么用过"作为 hint 传进来。
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Mapping, Sequence
from typing import Any

MAX_ARRAY = 48
MAX_MATRIX_ROWS = 16
MAX_MATRIX_COLS = 16
MAX_GRAPH_NODES = 24
MAX_GRAPH_EDGES = 60
MAX_TREE_NODES = 48
MAX_TREE_DEPTH = 8
MAX_LIST_NODES = 20
MAX_SET_ITEMS = 32
MAX_TEXT = 48
MAX_TEXT_CHARS = 80

SCALAR = (bool, int, float, str)

# hint 只影响形态选择，不参与排序
VALID_HINTS = {"array", "matrix", "graph", "tree", "linked-list", "queue", "stack", "set", "text"}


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
    elif depth < 2 and isinstance(value, (set, frozenset)):
        text = "{" + ", ".join(display(item, depth + 1) for item in list(value)[:6]) + ("…}" if len(value) > 6 else "}")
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


# ── 线性结构 ──────────────────────────────────────────────────
def _as_array(seq: Sequence[Any]) -> dict[str, Any]:
    clipped = list(seq)[:MAX_ARRAY]
    return {"kind": "array", "items": [to_cell(item) for item in clipped]}


def _as_stack(seq: Sequence[Any]) -> dict[str, Any]:
    items = [to_cell(item) for item in list(seq)[:MAX_ARRAY]]
    return {"kind": "stack", "items": items, "top": len(items) - 1}


def _as_queue(seq: Sequence[Any]) -> dict[str, Any]:
    items = [to_cell(item) for item in list(seq)[:MAX_ARRAY]]
    return {"kind": "queue", "items": items, "head": 0}


def _as_set(values: Any) -> dict[str, Any]:
    items = sorted((to_cell(item) for item in list(values)[:MAX_SET_ITEMS]), key=lambda item: str(item))
    return {"kind": "set", "items": items, "truncated": len(values) > MAX_SET_ITEMS}


def _as_text(value: str) -> dict[str, Any]:
    return {
        "kind": "text",
        "chars": list(value[:MAX_TEXT_CHARS]),
        "truncated": len(value) > MAX_TEXT_CHARS,
    }


def _as_matrix(rows: Sequence[Sequence[Any]]) -> dict[str, Any]:
    clipped = list(rows)[:MAX_MATRIX_ROWS]
    width = min(max((len(row) for row in clipped), default=0), MAX_MATRIX_COLS)
    body = [
        [to_cell(item) for item in list(row)[:width]] + [""] * (width - min(len(row), width))
        for row in clipped
    ]
    truncated = len(rows) > MAX_MATRIX_ROWS or any(len(row) > MAX_MATRIX_COLS for row in clipped)
    return {"kind": "matrix", "rows": body, "truncated": truncated}


def _as_record(obj: Any) -> dict[str, Any] | None:
    """普通对象 → 属性表。不是树、不是链表，也至少能看到 self.x 变成了多少。"""
    try:
        attributes = vars(obj)
    except TypeError:
        return None
    if not attributes:
        return None
    rows = [
        [name, to_cell(value)]
        for name, value in list(attributes.items())[:MAX_MATRIX_ROWS]
        if not name.startswith("__") and not callable(value)
    ]
    if not rows:
        return None
    return {
        "kind": "matrix",
        "rows": rows,
        "row_labels": None,
        "col_labels": ["属性", "值"],
        "truncated": len(rows) > MAX_MATRIX_ROWS,
    }


# ── 图 ────────────────────────────────────────────────────────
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


# ── 树 / 链表 ────────────────────────────────────────────────
def _has_field(value: Any, name: str) -> bool:
    """对象上"真的有"这个字段吗。

    不能用 hasattr：我们自己注入的 Tracer 有 __getattr__ 兜底，
    `hasattr(tracer, "left")` 永远为真，会被误判成树节点。
    实例属性在 __dict__ 里，类属性/属性方法在类型上。
    """
    if name in getattr(value, "__dict__", {}):
        return True
    return hasattr(type(value), name)


def _field(value: Any, name: str) -> Any:
    """读字段，顺手把"兜底出来的可调用对象"当成没有。"""
    raw = getattr(value, name, None)
    return None if callable(raw) else raw


def _node_value(node: Any) -> Any:
    if isinstance(node, Mapping):
        for key in ("val", "value", "key", "data", "label", "name"):
            if key in node:
                return node[key]
        return "?"
    for attr in ("val", "value", "key", "data"):
        if _has_field(node, attr):
            found = _field(node, attr)
            if found is not None:
                return found
    return type(node).__name__


def _children_of(node: Any) -> list[tuple[str, Any]]:
    """返回 [(路径后缀, 子节点)]。支持 children 列表和 left/right 两种写法。"""
    if isinstance(node, Mapping):
        for key in ("children", "kids", "childs"):
            children = node.get(key)
            if isinstance(children, (list, tuple)):
                return [(f".{key}[{index}]", child) for index, child in enumerate(children) if child is not None]
        left, right = node.get("left"), node.get("right")
        return [(name, child) for name, child in ((".left", left), (".right", right)) if child is not None]

    children = _field(node, "children")
    if isinstance(children, (list, tuple)):
        return [(f".children[{index}]", child) for index, child in enumerate(children) if child is not None]
    left, right = _field(node, "left"), _field(node, "right")
    return [(name, child) for name, child in ((".left", left), (".right", right)) if child is not None]


def _looks_like_tree(value: Any) -> bool:
    if isinstance(value, SCALAR) or isinstance(value, (list, tuple, set, frozenset)):
        return False
    if isinstance(value, Mapping):
        return any(key in value for key in ("left", "right", "children", "kids"))
    return any(_has_field(value, attr) for attr in ("left", "right", "children"))


def _as_tree(root: Any) -> dict[str, Any] | None:
    nodes: list[dict[str, Any]] = []
    seen: set[int] = set()

    def walk(node: Any, path: str, depth: int) -> str | None:
        if node is None or depth > MAX_TREE_DEPTH or len(nodes) >= MAX_TREE_NODES:
            return None
        if id(node) in seen:
            return None
        seen.add(id(node))

        record: dict[str, Any] = {"id": path, "value": to_cell(_node_value(node)), "left": None, "right": None}
        nodes.append(record)

        children = _children_of(node)
        binary = len(children) <= 2 and all(suffix in (".left", ".right") for suffix, _ in children)
        if binary:
            for suffix, child in children:
                key = suffix.lstrip(".")
                record[key] = walk(child, f"{path}{suffix}", depth + 1)
        else:
            record["children"] = []
            for suffix, child in children:
                placed = walk(child, f"{path}{suffix}", depth + 1)
                if placed is not None:
                    record["children"].append(placed)
        return path

    if walk(root, "root", 0) is None:
        return None
    return {"kind": "tree", "nodes": nodes, "root": "root", "layout": "inorder", "array": None}


def _looks_like_list_node(value: Any) -> bool:
    return (
        value is not None
        and not isinstance(value, SCALAR)
        and not isinstance(value, (list, tuple, Mapping, set, frozenset))
        and _has_field(value, "next")
        and any(_has_field(value, attr) for attr in ("val", "value", "key", "data"))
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


# ── 主入口 ───────────────────────────────────────────────────
def infer(value: Any, hint: str | None = None) -> dict[str, Any] | None:
    """把一个值转成可视化状态；认不出来就返回 None。

    hint 来自静态分析（这个变量被 .append/.pop 怎么用过），只影响形态选择。
    """
    hint = hint if hint in VALID_HINTS else None

    # 集合与字符串不看形状，类型本身就是答案
    if isinstance(value, (set, frozenset)):
        return _as_set(value)
    if isinstance(value, str):
        return _as_text(value)

    if isinstance(value, deque):
        return _as_queue(value) if hint in (None, "queue", "array") else _as_array(value)

    if hint == "stack" and isinstance(value, (list, tuple)):
        return _as_stack(value)
    if hint == "queue" and isinstance(value, (list, tuple, deque)):
        return _as_queue(value)

    if isinstance(value, Mapping):
        # {"val": 1, "children": [...]} 这种"字典当节点"的写法很常见
        if _looks_like_tree(value):
            tree = _as_tree(value)
            if tree is not None:
                return tree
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
        if hint == "matrix" and all(isinstance(row, (list, tuple)) and _scalar_seq(row) for row in items):
            return _as_matrix(items)  # type: ignore[arg-type]
        if _scalar_seq(items):
            return _as_array(items)
        if all(isinstance(row, (list, tuple)) and _scalar_seq(row) for row in items):
            return _as_matrix(items)  # type: ignore[arg-type]
        if all(isinstance(item, (list, tuple)) and len(item) >= 2 for item in items):
            return _as_graph_from_edges(items)
        return None

    if _looks_like_tree(value):
        return _as_tree(value)
    if _looks_like_list_node(value):
        return _as_linked(value)
    if not callable(value) and not isinstance(value, type):
        record = _as_record(value)
        if record is not None:
            return record
    return None


def _size_of(state: dict[str, Any]) -> int:
    kind = state["kind"]
    if kind in ("array", "stack", "queue", "set"):
        return len(state.get("items", []))
    if kind == "text":
        return len(state["chars"])
    if kind == "matrix":
        return len(state["rows"]) * max((len(row) for row in state["rows"]), default=1)
    if kind in ("tree", "linked-list"):
        return len(state["nodes"])
    if kind == "graph":
        return len(state["edges"])
    return 1


# 谁更"像主角"。数值大 = 更优先。
# 注意：hint 只改变形态，不额外加分——否则一个被 append 过的列表会盖过真正的图。
KIND_PRIORITY = {
    "array": 100,
    "matrix": 96,
    "graph": 92,
    "tree": 90,
    "linked-list": 86,
    "queue": 84,
    "stack": 82,
    "set": 78,
    "text": 60,
}


def rank(
    namespace: Mapping[str, Any],
    hints: Mapping[str, str] | None = None,
    prefer: str | None = None,
    limit: int = 4,
) -> list[tuple[str, dict[str, Any]]]:
    """排出"这一步值得画的东西"，第一个是主舞台。

    prefer 是上一步的主舞台变量名：只要它还在、还能画，就继续当主舞台。
    没有这条粘性，画面会在数组和图之间跳，看起来像 bug。
    """
    hints = hints or {}
    candidates: list[tuple[int, str, int, dict[str, Any]]] = []
    seen_objects: set[int] = set()

    for name, value in namespace.items():
        if name.startswith("_") or callable(value) or isinstance(value, type):
            continue
        # 我们注入的运行时对象（Tracer）不是用户的数据，永远不该上台
        if type(value).__module__.startswith("app."):
            continue
        identity = id(value)
        if identity in seen_objects:
            # a 和 b 指向同一个列表时只画一次（保留分高的那个）
            continue
        state = infer(value, hints.get(name))
        if state is None:
            continue
        seen_objects.add(identity)
        score = KIND_PRIORITY.get(state["kind"], 0) * 1000 + min(_size_of(state), 200)
        candidates.append((score, name, identity, state))

    if not candidates:
        return []

    # 字符串通常只是"当前处理的元素"，有别的图就没必要占一张卫星卡。
    # 只有整段代码只跟字符串打交道时（反串、逐字符统计）才画它。
    non_text = [item for item in candidates if item[3]["kind"] != "text"]
    if non_text:
        candidates = non_text

    candidates.sort(key=lambda item: (-item[0], item[1]))
    picked: list[tuple[str, dict[str, Any]]] = []

    if prefer:
        preferred = next((item for item in candidates if item[1] == prefer), None)
        if preferred is not None:
            picked.append((preferred[1], preferred[3]))

    for _, name, _, state in candidates:
        if len(picked) >= limit:
            break
        if any(name == existing for existing, _ in picked):
            continue
        picked.append((name, state))

    return picked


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

    if previous.get("kind") == "text" and current.get("kind") == "text":
        before, after = previous["chars"], current["chars"]
        return [
            {"target": f"text[{index}]", "kind": "active"}
            for index in range(min(len(before), len(after)))
            if before[index] != after[index]
        ][:12]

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
