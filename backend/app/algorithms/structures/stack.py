"""栈：用括号匹配来演示。

为什么选它：括号匹配是栈最经典的真实用途，而且 push / pop 的因果关系一眼能看懂——
遇到左括号就压栈，遇到右括号就必须和栈顶配对，配不上直接判错。
"""

from __future__ import annotations

from app.algorithms.linear import StackTracer

PAIRS = {")": "(", "]": "[", "}": "{"}
OPENERS = set(PAIRS.values())


def bracket_match(items, trace: StackTracer, text: str):
    trace.init(f"准备检查 {len(text)} 个括号", n=len(text))
    for index, char in enumerate(text):
        if char in OPENERS:
            trace.push(char, f"遇到左括号 {char}，压入栈中等待配对", i=index, ch=char)
        else:
            if len(trace) == 0:
                trace.done(f"第 {index + 1} 个字符 {char} 没有可配对的左括号，不合法")
                return
            top = trace.peek(f"遇到右括号 {char}，先看栈顶是不是配对的左括号", i=index, ch=char)
            if PAIRS[char] != top:
                trace.done(f"栈顶是 {top}，与 {char} 不匹配，不合法")
                return
            trace.pop(f"{top} 与 {char} 配对成功，弹出栈顶", i=index, ch=char)
    if len(trace) > 0:
        trace.done(f"扫描结束，栈里还剩 {len(trace)} 个未配对的左括号，不合法")
    else:
        trace.done("扫描结束，栈为空，所有括号都配对成功")