"""第一阶段的三段预设代码。

刻意写成"教科书原样"——没有 trace 埋点、没有辅助函数。
这正是 sys.settrace 相对手写埋点的优势：演示代码本身就是学生要读的那段代码。
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Demo:
    slug: str
    title: str
    summary: str
    difficulty: str
    """讲什么：展示给学生的一句话定位"""
    focus: str
    source: str


CALL_STACK = Demo(
    slug="call-stack",
    title="函数调用与返回",
    summary="调用一个函数，参数传进去，局部变量长出来，返回值带回来。",
    difficulty="beginner",
    focus="一次完整的调用：参数绑定 → 局部变量 → return",
    source='''def greet(name):
    message = "Hello, " + name
    return message


result = greet("AlgoLens")
''',
)

MULTI_PARAMS = Demo(
    slug="multi-params",
    title="多参数传递",
    summary="多个参数按位置绑定到形参，各自成为独立的局部变量。",
    difficulty="beginner",
    focus="多个形参如何同时出现在同一个帧里",
    source='''def make_range(start, stop, step):
    values = []
    current = start
    while current < stop:
        values.append(current)
        current = current + step
    return values


numbers = make_range(1, 10, 3)
''',
)

NESTED_CALLS = Demo(
    slug="nested-calls",
    title="多层函数调用",
    summary="A 调 B、B 调 C：栈一层层长高，再一层层收回。",
    difficulty="intermediate",
    focus="调用栈的增长与收缩，以及返回值如何逐层传回",
    source='''def level_three(x):
    result = x * 3
    return result


def level_two(x):
    value = level_three(x + 1)
    return value + 10


def level_one(x):
    total = level_two(x + 1)
    return total * 2


final = level_one(1)
''',
)

DEMOS: dict[str, Demo] = {
    demo.slug: demo for demo in (CALL_STACK, MULTI_PARAMS, NESTED_CALLS)
}

# 主题清单：第一阶段只上线"函数调用"，其余明确标注即将开放
TOPICS = [
    {
        "id": "calls",
        "name": "函数调用",
        "en": "Function Calls",
        "summary": "参数、局部变量、返回值，以及调用栈如何增长和收缩。",
        "available": True,
        "slugs": ["call-stack", "multi-params", "nested-calls"],
    },
    {
        "id": "recursion",
        "name": "递归",
        "en": "Recursion",
        "summary": "同一个函数在栈上出现多层，基线条件决定什么时候开始收回。",
        "available": False,
        "slugs": [],
    },
    {
        "id": "scope",
        "name": "变量作用域",
        "en": "Variable Scope",
        "summary": "局部、全局、闭包：一个名字到底指向哪一层。",
        "available": False,
        "slugs": [],
    },
    {
        "id": "reference",
        "name": "对象引用",
        "en": "Object References",
        "summary": "可变对象传进函数后，改动为什么会影响外面。",
        "available": False,
        "slugs": [],
    },
    {
        "id": "higher-order",
        "name": "高阶函数",
        "en": "Higher-Order Functions",
        "summary": "函数作为参数和返回值，调用栈上多出一层间接。",
        "available": False,
        "slugs": [],
    },
    {
        "id": "oop",
        "name": "面向对象方法",
        "en": "Methods",
        "summary": "self 从哪来、方法帧里的第一个参数是什么。",
        "available": False,
        "slugs": [],
    },
]