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
    """属于哪个主题（对应 TOPICS 里的 id）"""
    topic: str
    """讲什么：展示给学生的一句话定位"""
    focus: str
    source: str


CALL_STACK = Demo(
    slug="call-stack",
    title="函数调用与返回",
    summary="调用一个函数，参数传进去，局部变量长出来，返回值带回来。",
    difficulty="beginner",
    topic="calls",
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
    topic="calls",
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
    topic="calls",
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


FACTORIAL = Demo(
    slug="factorial",
    title="递归：阶乘",
    summary="同一个函数在栈上叠了四层，基线条件一到就开始逐层返回。"
    "返回值沿栈往下带，每一层再乘上自己的 n。",
    difficulty="beginner",
    topic="recursion",
    focus="递归的「展开 → 触底 → 收回」三步曲",
    source='''def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)


result = factorial(4)
''',
)

FIB = Demo(
    slug="fib",
    title="递归：斐波那契",
    summary="fib(4) 会反复调用 fib(2)、fib(1)。栈上能看到同一段代码被"
    "重复展开——这就是朴素递归慢的原因。",
    difficulty="intermediate",
    topic="recursion",
    focus="重复子问题：同一个函数被反复展开",
    source='''def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


value = fib(4)
''',
)

SCOPE_GLOBAL = Demo(
    slug="scope-global",
    title="作用域：局部与全局",
    summary="函数里的 total 和外面的 total 是不是同一个？加了 global 之后，"
    "赋值会写到哪一层的变量上。",
    difficulty="beginner",
    topic="scope",
    focus="global 让赋值打到模块作用域，而不是新建一个局部变量",
    source='''total = 0


def add(n):
    global total
    total = total + n
    return total


first = add(3)
second = add(4)
''',
)

SCOPE_CLOSURE = Demo(
    slug="scope-closure",
    title="作用域：闭包",
    summary="make_counter 返回了内部的 step。step 被调用时，make_counter 的帧早就没了，"
    "但 count 还活着——它被闭包捕获了。",
    difficulty="intermediate",
    topic="scope",
    focus="变量的寿命由闭包决定，不由「谁还在栈上」决定",
    source='''def make_counter():
    count = 0

    def step():
        nonlocal count
        count = count + 1
        return count

    return step


counter = make_counter()
a = counter()
b = counter()
''',
)

REFERENCE_MUTABLE = Demo(
    slug="reference-mutable",
    title="对象引用：可变对象",
    summary="把列表传进函数，函数里 append 一个元素——外面那个列表也变了。"
    "因为传的是同一个对象的引用，不是副本。",
    difficulty="beginner",
    topic="reference",
    focus="传参传的是引用；修改对象内容，调用方看得见",
    source='''def append_to(items, value):
    items.append(value)
    return len(items)


numbers = [1, 2, 3]
size = append_to(numbers, 4)
''',
)

REFERENCE_REBIND = Demo(
    slug="reference-rebind",
    title="对象引用：重新绑定",
    summary="同样是把变量传进去，这次函数里做的是 n = n + 1。"
    "外面的 count 一点没变——因为这是重新绑定，不是修改对象。",
    difficulty="intermediate",
    topic="reference",
    focus="重新绑定只改本地名字，不影响调用方",
    source='''def bump(n):
    n = n + 1
    return n


count = 10
result = bump(count)
''',
)

HIGHER_ARGUMENT = Demo(
    slug="higher-order-argument",
    title="高阶函数：函数做参数",
    summary="apply_twice 收到了一个函数 double，然后调用了两次。"
    "帧里的 fn 显示成 <function double>。",
    difficulty="intermediate",
    topic="higher-order",
    focus="函数也是值，可以作为参数传进另一层调用",
    source='''def apply_twice(fn, value):
    first = fn(value)
    second = fn(first)
    return second


def double(x):
    return x * 2


result = apply_twice(double, 5)
''',
)

HIGHER_RETURN = Demo(
    slug="higher-order-return",
    title="高阶函数：函数做返回值",
    summary="make_multiplier 不返回数字，而是返回一个函数。"
    "返回出来的 multiply 记住了创建它时的 factor。",
    difficulty="advanced",
    topic="higher-order",
    focus="工厂函数：用闭包把配置「存」进返回的函数里",
    source='''def make_multiplier(factor):
    def multiply(value):
        return value * factor

    return multiply


triple = make_multiplier(3)
result = triple(7)
''',
)

DEMOS: dict[str, Demo] = {
    demo.slug: demo
    for demo in (
        CALL_STACK,
        MULTI_PARAMS,
        NESTED_CALLS,
        FACTORIAL,
        FIB,
        SCOPE_GLOBAL,
        SCOPE_CLOSURE,
        REFERENCE_MUTABLE,
        REFERENCE_REBIND,
        HIGHER_ARGUMENT,
        HIGHER_RETURN,
    )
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
        "available": True,
        "slugs": ["factorial", "fib"],
    },
    {
        "id": "scope",
        "name": "变量作用域",
        "en": "Variable Scope",
        "summary": "局部、全局、闭包：一个名字到底指向哪一层。",
        "available": True,
        "slugs": ["scope-global", "scope-closure"],
    },
    {
        "id": "reference",
        "name": "对象引用",
        "en": "Object References",
        "summary": "可变对象传进函数后，改动为什么会影响外面。",
        "available": True,
        "slugs": ["reference-mutable", "reference-rebind"],
    },
    {
        "id": "higher-order",
        "name": "高阶函数",
        "en": "Higher-Order Functions",
        "summary": "函数作为参数和返回值，调用栈上多出一层间接。",
        "available": True,
        "slugs": ["higher-order-argument", "higher-order-return"],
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