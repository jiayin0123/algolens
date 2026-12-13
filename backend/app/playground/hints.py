"""静态线索：在跑之前先读一遍源码，看每个变量"被怎么用过"。

为什么需要它：只看运行时的值形状，`[1, 2, 3]` 既是数组、也可能是栈或队列，
三者的值一模一样。真正区分它们的是**操作**：

    st.append(x); st.pop()        → 栈（后进先出）
    q.append(x);  q.pop(0)        → 队列（先进先出）
    q.popleft()                   → 队列（deque 的语义）
    s.add(x)                      → 集合

这些在 AST 里看得一清二楚，而且不需要用户写任何注解。
只扫一遍源码（毫秒级），结果作为 hint 传给推断器。

原则：**hint 只改形态，不改排序**。被 append 过的列表不会因此盖过真正的图——
否则 BFS 里 queue 会把 adj 挤下主舞台，用户就看不到图了。
"""

from __future__ import annotations

import ast

# 这些方法说明"这个对象是按某种纪律在用的"
_QUEUE_METHODS = {"popleft", "appendleft", "put", "get"}
_STACK_METHODS = {"append", "push"}
_SET_METHODS = {"add", "discard"}


def _target_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    return None


def _call_name(node: ast.AST) -> str | None:
    """foo(...) → "foo"；obj.foo(...) → "foo"。"""
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _is_set_literal(node: ast.AST) -> bool:
    return isinstance(node, ast.Set)


def _is_matrix_literal(node: ast.AST) -> bool:
    return (
        isinstance(node, (ast.List, ast.Tuple))
        and len(node.elts) > 0
        and all(isinstance(item, (ast.List, ast.Tuple)) for item in node.elts)
    )


def _annotation_kind(node: ast.AST | None) -> str | None:
    """从类型注解里读意图：list[int] → array，list[list[int]] → matrix，set[int] → set。"""
    if node is None:
        return None
    if isinstance(node, ast.Subscript):
        base = node.value
        base_name = base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
        inner = node.slice
        if base_name in ("list", "List", "Sequence"):
            if isinstance(inner, ast.Subscript):
                inner_base = inner.value
                inner_name = inner_base.id if isinstance(inner_base, ast.Name) else getattr(inner_base, "attr", "")
                if inner_name in ("list", "List"):
                    return "matrix"
            return "array"
        if base_name in ("set", "Set", "frozenset", "FrozenSet"):
            return "set"
        if base_name in ("deque", "Deque"):
            return "queue"
        if base_name in ("dict", "Dict", "Mapping"):
            return None
    if isinstance(node, ast.Name):
        if node.id in ("set", "frozenset"):
            return "set"
        if node.id in ("deque",):
            return "queue"
    return None


def analyze(source_or_tree: ast.AST) -> dict[str, str]:
    """返回 {变量名: 形态}。识别不出来的变量不出现在结果里。"""
    if isinstance(source_or_tree, str):
        try:
            tree = ast.parse(source_or_tree)
        except SyntaxError:
            return {}
    else:
        tree = source_or_tree

    operations: dict[str, set[str]] = {}
    explicit: dict[str, str] = {}

    for node in ast.walk(tree):
        # q = deque(...) / s = set(...) / dp = [[0] * n for _ in range(m)]
        if isinstance(node, ast.Assign):
            name = _target_name(node.targets[0]) if len(node.targets) == 1 else None
            if name:
                constructor = _call_name(node.value)
                if constructor in ("deque",):
                    explicit[name] = "queue"
                elif constructor in ("set", "frozenset"):
                    explicit[name] = "set"
                elif _is_set_literal(node.value):
                    explicit[name] = "set"
                elif _is_matrix_literal(node.value):
                    explicit[name] = "matrix"

        if isinstance(node, ast.AnnAssign):
            name = _target_name(node.target)
            kind = _annotation_kind(node.annotation)
            if name and kind:
                explicit[name] = kind

        # st.append(x) / q.pop(0) / s.add(x)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            owner = _target_name(node.func.value)
            if owner:
                attribute = node.func.attr
                operations.setdefault(owner, set()).add(attribute)
                # pop 带参数说明动的是头部（队列），不带参数才是栈顶
                if attribute == "pop" and node.args:
                    operations[owner].add("pop_head")

    hints: dict[str, str] = {}
    for name, kind in explicit.items():
        hints[name] = kind

    for name, used in operations.items():
        if name in hints:
            continue
        if used & _QUEUE_METHODS or "pop_head" in used:
            hints[name] = "queue"
        elif used & _SET_METHODS:
            hints[name] = "set"
        elif used & _STACK_METHODS and "pop" in used:
            hints[name] = "stack"
        elif used & _STACK_METHODS:
            # 只 append 没 pop：更像数组，交给形状推断
            continue

    return hints
