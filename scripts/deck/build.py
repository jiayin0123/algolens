"""生成 AlgoLens 的课程答辩 PPT。

设计沿用项目本身的设计系统（暖纸白底 + 单一冷强调 + 细发丝线），
而不是 PowerPoint 默认模板——演示时的观感要和产品一致。
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs" / "deck-assets"
OUT = ROOT / "docs" / "AlgoLens-课程答辩.pptx"

# ── 设计 token（与 frontend/src/styles/tokens.css 一致）──────────
CANVAS = RGBColor(0xFB, 0xFA, 0xF8)
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x19, 0x17)
INK2 = RGBColor(0x4F, 0x4C, 0x45)
INK3 = RGBColor(0x6F, 0x6A, 0x60)
ACCENT = RGBColor(0x5B, 0x5B, 0xD6)
BORDER = RGBColor(0xE6, 0xE2, 0xDA)
SUCCESS = RGBColor(0x0F, 0x76, 0x6E)
DANGER = RGBColor(0x9F, 0x12, 0x39)

FONT = "Microsoft YaHei"
MONO = "Consolas"

MARGIN = 0.85
SLIDE_W = 13.333
SLIDE_H = 7.5
CONTENT_W = SLIDE_W - 2 * MARGIN

prs = Presentation()
prs.slide_width = Inches(SLIDE_W)
prs.slide_height = Inches(SLIDE_H)
BLANK = prs.slide_layouts[6]


# ── 基础工具 ────────────────────────────────────────────
def new_slide():
    slide = prs.slides.add_slide(BLANK)
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = CANVAS
    return slide


def text(
    slide,
    value: str,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    size: float = 16,
    color: RGBColor = INK,
    bold: bool = False,
    font: str = FONT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line_spacing: float = 1.35,
    space_after: float = 0,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0

    for index, line in enumerate(value.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
        paragraph.space_after = Pt(space_after)
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.name = font
    return box


def rule(slide, *, top: float, left: float = MARGIN, width: float = CONTENT_W, color=BORDER):
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Emu(9525)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    line.shadow.inherit = False
    return line


def label(slide, value: str):
    text(slide, value.upper(), left=MARGIN, top=0.52, width=CONTENT_W, height=0.25,
         size=10.5, color=INK3)


def title(slide, value: str, *, size: float = 33, top: float = 0.86):
    text(slide, value, left=MARGIN, top=top, width=CONTENT_W, height=1.1,
         size=size, color=INK, bold=True, line_spacing=1.2)


def page_number(slide, index: int, total: int):
    text(slide, f"{index:02d}", left=SLIDE_W - MARGIN - 0.6, top=SLIDE_H - 0.62,
         width=0.6, height=0.3, size=10, color=INK3, font=MONO, align=PP_ALIGN.RIGHT)
    text(slide, f"AlgoLens · {index}/{total}", left=MARGIN, top=SLIDE_H - 0.62,
         width=4.5, height=0.3, size=10, color=INK3)


def picture_fit(slide, path: Path, *, left: float, top: float, width: float, height: float):
    """按原比例放进给定框，居中，不拉伸。"""
    from PIL import Image

    with Image.open(path) as image:
        ratio = image.size[0] / image.size[1]

    box_ratio = width / height
    if ratio > box_ratio:
        draw_w = width
        draw_h = width / ratio
    else:
        draw_h = height
        draw_w = height * ratio

    offset_x = left + (width - draw_w) / 2
    offset_y = top + (height - draw_h) / 2

    frame = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height),
    )
    frame.fill.background()
    frame.line.color.rgb = BORDER
    frame.line.width = Pt(0.75)
    frame.shadow.inherit = False
    frame.adjustments[0] = 0.02

    slide.shapes.add_picture(
        str(path), Inches(offset_x + 0.06), Inches(offset_y + 0.06),
        Inches(draw_w - 0.12), Inches(draw_h - 0.12),
    )


TOTAL = 12


# ── 01 封面 ─────────────────────────────────────────────
slide = new_slide()
text(slide, "PYTHON 课程设计", left=MARGIN, top=1.55, width=CONTENT_W, height=0.3,
     size=11, color=INK3)
text(slide, "AlgoLens", left=MARGIN, top=1.95, width=CONTENT_W, height=1.4,
     size=72, color=INK, bold=True, line_spacing=1.0)
text(slide, "交互式算法与系统可视化平台", left=MARGIN, top=3.35, width=CONTENT_W,
     height=0.6, size=26, color=ACCENT, bold=True)
text(slide, "把「程序怎么跑」变成可以逐帧回放的东西——\n"
           "代码行、数据结构、动画、讲解，四者由同一份数据驱动。",
     left=MARGIN, top=4.2, width=8.4, height=1.0, size=15, color=INK2, line_spacing=1.6)

rule(slide, top=5.62)
text(slide, "Python · FastAPI · Pydantic · React · TypeScript", left=MARGIN, top=5.8,
     width=7.2, height=0.3, size=11, color=INK3, font=MONO)
text(slide, "25 个算法  ·  1869 个后端测试  ·  单命令启动", left=MARGIN, top=6.15,
     width=8.0, height=0.3, size=11, color=INK3)
page_number(slide, 1, TOTAL)


# ── 02 问题 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "动机")
title(slide, "看得懂代码，不等于看懂执行")

gaps = [
    ("01", "现在运行到第几行？", "代码和状态之间没有映射，只能靠猜。"),
    ("02", "为什么在这里交换？", "只看到了结果，没看到动机。"),
    ("03", "换个输入还会吗？", "会背流程，但说不清分支从哪来。"),
    ("04", "O(n log n) 凭什么？", "复杂度是背下来的，不是推出来的。"),
]
for index, (number, head, body) in enumerate(gaps):
    top = 2.28 + index * 1.09
    text(slide, number, left=MARGIN, top=top, width=0.6, height=0.3,
         size=11, color=ACCENT, font=MONO)
    text(slide, head, left=MARGIN + 0.62, top=top - 0.02, width=6.0, height=0.32,
         size=16, color=INK, bold=True)
    text(slide, body, left=MARGIN + 0.62, top=top + 0.36, width=6.0, height=0.3,
         size=12.5, color=INK3)
    rule(slide, top=top + 0.86, width=6.9)

text(slide, "缺的不是动画，\n是「执行过程的逐帧还原\n+ 为什么这样 + 对应哪一行」。",
     left=8.5, top=2.45, width=4.0, height=2.6, size=17, color=INK, bold=True,
     line_spacing=1.7)
rule(slide, top=2.3, left=8.5, width=0.9, color=ACCENT)
page_number(slide, 2, TOTAL)


# ── 03 产品全景 ─────────────────────────────────────────
slide = new_slide()
label(slide, "产品")
title(slide, "四个板块，共用一套播放器")

blocks = [
    ("算法库", "19 个算法 · 5 类结构形态", "排序 / 查找 / 数据结构 / 图论 / 分析"),
    ("函数实验室", "调用栈可视化", "参数、局部变量、返回值"),
    ("调度算法", "FCFS / SJF / 优先级 / 轮转", "同一组进程，四条时间轴"),
    ("死锁", "等待关系图找环", "交叉加锁 vs 统一加锁顺序"),
]
for index, (head, sub, body) in enumerate(blocks):
    top = 2.35 + index * 0.95
    text(slide, head, left=MARGIN, top=top, width=3.0, height=0.3,
         size=14, color=INK, bold=True)
    text(slide, sub, left=MARGIN + 3.1, top=top + 0.02, width=3.3, height=0.3,
         size=11.5, color=ACCENT, font=MONO)
    text(slide, body, left=MARGIN + 3.1, top=top + 0.34, width=3.3, height=0.28,
         size=11, color=INK3)
    rule(slide, top=top + 0.78, width=5.9)

picture_fit(slide, ASSETS / "home.png", left=6.95, top=2.2, width=5.5, height=4.4)
text(slide, "首页：算法库索引用表格而不是卡片墙", left=6.95, top=6.68, width=5.5,
     height=0.3, size=10.5, color=INK3)
page_number(slide, 3, TOTAL)


# ── 04 核心机制 ─────────────────────────────────────────
slide = new_slide()
label(slide, "架构")
title(slide, "一个游标，驱动四个面板")

steps = [
    ("Python 执行", "真实跑算法"),
    ("记录步骤", "每步一份全量快照"),
    ("前端渲染", "按游标取第 i 帧"),
]
for index, (head, body) in enumerate(steps):
    left = MARGIN + index * 3.9
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.35), Inches(3.1), Inches(1.25)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = SURFACE
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    shape.adjustments[0] = 0.06
    text(slide, head, left=left + 0.28, top=2.55, width=2.6, height=0.35,
         size=15, color=INK, bold=True)
    text(slide, body, left=left + 0.28, top=2.95, width=2.6, height=0.35,
         size=11.5, color=INK3)

for index in range(2):
    text(slide, "→", left=MARGIN + 3.2 + index * 3.9, top=2.8, width=0.6, height=0.4,
         size=20, color=INK3, font=MONO)

text(slide, "所有面板都从同一个 cursor 派生，禁止各自维护局部索引。",
     left=MARGIN, top=4.05, width=CONTENT_W, height=0.4, size=15, color=INK, bold=True)

points = [
    ("全量快照，不做增量", "回退、跳转、分享某一步都是 O(1)，不需要重放算法。"),
    ("六种数据结构形态", "数组 / 栈 / 队列 / 链表 / 树 / 图，按 state.kind 分发渲染器。"),
    ("播放器不认识算法", "加 19 个算法、4 个形态，播放器一行没改。"),
]
for index, (head, body) in enumerate(points):
    top = 4.72 + index * 0.82
    text(slide, head, left=MARGIN, top=top, width=3.4, height=0.3,
         size=12.5, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 3.6, top=top + 0.02, width=8.0, height=0.3,
         size=12, color=INK2)
page_number(slide, 4, TOTAL)


# ── 05 行号同步 ─────────────────────────────────────────
slide = new_slide()
label(slide, "技术难点")
title(slide, "代码行为什么永远不会错位")

text(slide, "行号错一格，页面照常渲染，只是高亮了错误的行——这是本项目唯一「错了也不报错」的地方。\n"
           "所以不能只靠一层机制。",
     left=MARGIN, top=1.95, width=CONTENT_W, height=0.6, size=13, color=INK2,
     line_spacing=1.55)

layers = [
    ("L1", "从调用栈取行号", "sys._getframe(1).f_lineno —— 行号即「这一行代码」，没有第二来源"),
    ("L2", "源码同源", "inspect.getsource(fn)，发过去的就是跑过的那段；加 import 也不变"),
    ("L3", "AST 校正", "用 ast 定位真实 def 行，规避装饰器造成的整体偏移"),
    ("L4", "测试护栏", "断言每步指向的行确实含 tracer 调用，并检查全行覆盖率"),
    ("L5", "前端防御", "越界不高亮；禁止根据事件类型去猜行号"),
]
for index, (code, head, body) in enumerate(layers):
    top = 2.85 + index * 0.72
    text(slide, code, left=MARGIN, top=top, width=0.6, height=0.3,
         size=11, color=ACCENT, font=MONO, bold=True)
    text(slide, head, left=MARGIN + 0.7, top=top - 0.02, width=2.6, height=0.3,
         size=13, color=INK, bold=True)
    text(slide, body, left=MARGIN + 3.4, top=top + 0.01, width=8.2, height=0.3,
         size=11.5, color=INK2)
    rule(slide, top=top + 0.56, width=11.6)

text(slide, "结论：不是「尽量对齐」，而是让错位在结构上不可能发生。",
     left=MARGIN, top=6.38, width=CONTENT_W, height=0.3, size=12.5, color=SUCCESS, bold=True)
page_number(slide, 5, TOTAL)


# ── 06 实证 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "实证")
title(slide, "点第 10 行，直接跳到执行它的那一步")

picture_fit(slide, ASSETS / "demoline.png", left=MARGIN, top=2.15, width=7.4, height=4.35)

text(slide, "为什么这个交互成立", left=8.55, top=2.3, width=4.0, height=0.3,
     size=12, color=ACCENT, bold=True)
text(slide, "代码面板里每一行都能点，\n跳到它第一次被执行的那一步。",
     left=8.55, top=2.72, width=4.0, height=0.8, size=13, color=INK2, line_spacing=1.6)

rule(slide, top=3.75, left=8.55, width=0.9, color=ACCENT)
text(slide, "别的可视化站做不到，\n因为它们的高亮行号\n是手写的或猜的。",
     left=8.55, top=3.95, width=4.0, height=1.0, size=12.5, color=INK3, line_spacing=1.6)

text(slide, "附带能力：URL 携带 inputs 与 step，\n把「看第 23 步」直接发给别人。",
     left=8.55, top=5.25, width=4.0, height=0.9, size=11.5, color=INK2, line_spacing=1.5)
page_number(slide, 6, TOTAL)


# ── 07 函数实验室 ───────────────────────────────────────
slide = new_slide()
label(slide, "模块二")
title(slide, "函数栈：演示代码一行都不用改")

points = [
    ("sys.settrace", "解释器本来就会报告「调用 / 行 / 返回」，不需要在演示代码里插 trace 调用。"),
    ("帧 = 函数 + 局部变量", "变量直接显示在各自的帧里，不另开面板。"),
    ("返回停留一帧", "先看到返回值，下一帧才出栈——否则返回值一闪而过。"),
    ("帧 id 单调递增", "为递归铺路：同名函数的多层调用必须能区分。"),
]
for index, (head, body) in enumerate(points):
    top = 2.35 + index * 1.05
    text(slide, head, left=MARGIN, top=top, width=4.4, height=0.3,
         size=13, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN, top=top + 0.34, width=4.4, height=0.55,
         size=11.5, color=INK2, line_spacing=1.5)

picture_fit(slide, ASSETS / "functions.png", left=5.75, top=2.2, width=6.7, height=4.3)
text(slide, "三层嵌套：栈从 1 层长到 4 层再逐层收回，返回值 9 → 19 → 38",
     left=5.75, top=6.62, width=6.7, height=0.3, size=10.5, color=INK3)
page_number(slide, 7, TOTAL)


# ── 08 调度 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "模块三")
title(slide, "同一组进程，四种排队方式")

rows = [
    ("FCFS 先来先服务", "6.00", "长作业把后面全堵住", INK2),
    ("SJF 短作业优先", "2.00", "平均等待最低，但长作业可能饿死", SUCCESS),
    ("优先级调度", "3.00", "低优先级可能饿死", INK2),
    ("时间片轮转 q=2", "4.67", "每片一换，人人都有响应", INK2),
]
text(slide, "平均等待时间", left=MARGIN, top=2.2, width=3.0, height=0.3,
     size=10.5, color=INK3)
for index, (head, value, note, color) in enumerate(rows):
    top = 2.55 + index * 0.98
    text(slide, head, left=MARGIN, top=top, width=3.5, height=0.3, size=12.5, color=INK)
    text(slide, value, left=MARGIN + 3.6, top=top - 0.1, width=0.9, height=0.4,
         size=19, color=color, font=MONO, bold=True)
    text(slide, note, left=MARGIN + 4.6, top=top + 0.03, width=1.6, height=0.3,
         size=10, color=INK3)
    rule(slide, top=top + 0.62, width=6.2)

text(slide, "SJF 的平均等待确实最低——教科书上的结论被数据证实了。",
     left=MARGIN, top=6.55, width=6.2, height=0.3, size=11.5, color=INK3)

picture_fit(slide, ASSETS / "scheduling.png", left=7.4, top=2.2, width=5.05, height=4.3)
page_number(slide, 8, TOTAL)


# ── 09 死锁 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "模块四")
title(slide, "等待关系成环，就是死锁")

text(slide, "调度解决「谁先用 CPU」，同步解决「谁能先拿资源」。",
     left=MARGIN, top=2.2, width=5.4, height=0.4, size=12.5, color=INK2)

cases = [
    ("交叉加锁", "T1 拿 A 要 B，T2 拿 B 要 A", "死锁", DANGER),
    ("统一加锁顺序", "两人都按 A → B 申请", "安全", SUCCESS),
]
for index, (head, body, tag, color) in enumerate(cases):
    top = 2.85 + index * 1.5
    text(slide, head, left=MARGIN, top=top, width=3.0, height=0.3,
         size=14, color=INK, bold=True)
    text(slide, tag, left=MARGIN + 3.1, top=top - 0.04, width=1.0, height=0.3,
         size=11, color=color, bold=True)
    text(slide, body, left=MARGIN, top=top + 0.38, width=5.4, height=0.3,
         size=11, color=INK3)
    rule(slide, top=top + 0.95, width=5.4)

text(slide, "执行顺序是写死的脚本，\n页面上明确标注了这一点——\n真实线程十次可能只死锁一次。",
     left=MARGIN, top=5.35, width=5.4, height=1.0, size=11.5, color=INK3, line_spacing=1.6)

picture_fit(slide, ASSETS / "deadlock.png", left=6.75, top=2.2, width=5.7, height=4.3)
page_number(slide, 9, TOTAL)


# ── 10 工程质量 ─────────────────────────────────────────
slide = new_slide()
label(slide, "工程质量")
title(slide, "断言的是协议，不是「不崩」")

stats = [
    ("1869", "后端测试", "协议不变量 I1–I8，对 25 个算法参数化跑"),
    ("189", "端到端", "播放、回退、代码同步、深链接、双主题"),
    ("139", "视觉审计", "28 个页面 × 4 档宽度 + WCAG AA 对比度"),
]
for index, (value, head, body) in enumerate(stats):
    left = MARGIN + index * 3.95
    text(slide, value, left=left, top=2.3, width=2.6, height=0.9,
         size=52, color=INK, font=MONO, bold=True)
    text(slide, head, left=left, top=3.3, width=3.0, height=0.3,
         size=13, color=ACCENT, bold=True)
    text(slide, body, left=left, top=3.72, width=3.4, height=0.8,
         size=11, color=INK3, line_spacing=1.5)

rule(slide, top=4.6)

text(slide, "几条真实断言", left=MARGIN, top=4.78, width=3.0, height=0.3,
     size=10.5, color=INK3)
examples = [
    "assert gantt_of(simulate(\"rr\", OPEN_SET, quantum=2)) == \"P1[0-2] P2[2-4] P3[4-5] P1[5-7] P2[7-9] P1[9-12]\"",
    "assert waits[\"sjf\"] == min(waits.values())      # SJF 平均等待必须最低",
    "assert code.lines[step.code_line - 1] 含 tracer 调用",
    "assert 统一加锁顺序的每一帧都不会被误判为死锁",
]
for index, line in enumerate(examples):
    text(slide, line, left=MARGIN, top=5.14 + index * 0.38, width=11.6, height=0.32,
         size=10, color=INK2, font=MONO)
page_number(slide, 10, TOTAL)


# ── 11 技术选型 ─────────────────────────────────────────
slide = new_slide()
label(slide, "取舍")
title(slide, "选了什么，放弃了什么")

columns = [
    ("决策", 0.0, 2.7),
    ("结论", 2.85, 4.6),
    ("理由", 7.6, 4.8),
]
for head, offset, width in columns:
    text(slide, head, left=MARGIN + offset, top=2.2, width=width, height=0.3,
         size=10.5, color=INK3)
rule(slide, top=2.5)

decisions = [
    ("前后端分工", "Python 拥有全部执行真相", "前端只消费 steps[]，不做任何算法推断"),
    ("步骤传递", "全量快照，不做增量 diff", "回退是 O(1)；教学规模下体积可接受"),
    ("代码展示", "自研只读高亮，不引 Monaco", "Monaco 单个 chunk 就近 1MB；接口已隔离，可随时替换"),
    ("图布局", "前端计算，后端只给拓扑", "布局是展示问题；换 2D/3D 不用改后端"),
    ("调度协议", "单独一套 ScheduleState", "调度没有「正在执行的代码行」，code_line 是死字段"),
]
for index, (head, decision, why) in enumerate(decisions):
    top = 2.72 + index * 0.85
    text(slide, head, left=MARGIN, top=top, width=2.7, height=0.3,
         size=12, color=INK, bold=True)
    text(slide, decision, left=MARGIN + 2.85, top=top, width=4.6, height=0.3,
         size=11.5, color=ACCENT)
    text(slide, why, left=MARGIN + 7.6, top=top, width=4.8, height=0.5,
         size=10.5, color=INK3, line_spacing=1.4)
    rule(slide, top=top + 0.62)
page_number(slide, 11, TOTAL)


# ── 12 局限与总结 ───────────────────────────────────────
slide = new_slide()
label(slide, "诚实")
title(slide, "它做不到的事")

limits = [
    ("代码面板暴露了 trace 调用",
     "因为高亮必须指向真正执行的那一行。去掉它需要 AST 改写，是独立的一块技术债。"),
    ("调度与死锁没有代码同步",
     "调度没有「正在执行的代码行」。硬填一个常数值只会造出无意义的字段。"),
    ("线程并发与 IPC 未实现",
     "真实线程调度不确定，教学需要最坏的交叉，只能编排；IPC 容易做成静态图。"),
]
for index, (head, body) in enumerate(limits):
    top = 2.3 + index * 1.15
    text(slide, "—", left=MARGIN, top=top, width=0.3, height=0.3, size=12, color=INK3)
    text(slide, head, left=MARGIN + 0.4, top=top, width=10.8, height=0.3,
         size=14, color=INK, bold=True)
    text(slide, body, left=MARGIN + 0.4, top=top + 0.38, width=10.6, height=0.5,
         size=11.5, color=INK2, line_spacing=1.5)

rule(slide, top=5.95, color=ACCENT)
text(slide, "25 个算法、4 个板块、1869 个测试——每一行都讲得清它为什么在那里。",
     left=MARGIN, top=6.2, width=CONTENT_W, height=0.4, size=15, color=INK, bold=True)
page_number(slide, 12, TOTAL)


OUT.parent.mkdir(parents=True, exist_ok=True)

# ── 演讲备注（讲稿，不是幻灯片内容）─────────────────────
NOTES = [
    # 01
    "开场（30 秒）\n"
    "我做的是一个算法和系统的可视化平台。\n"
    "一句话说清它和别的可视化站的区别：代码行、数据结构、动画、讲解，这四样东西是由同一份数据驱动出来的，不是各画各的。",
    # 02
    "痛点（1 分钟）\n"
    "举个具体例子：冒泡排序大家都会写。但如果我问——现在执行到第几行？为什么这里要交换？换成 [9,8,7] 还会一样吗？\n"
    "大部分人是答不上来的，因为看到的只有结果，没有过程。\n"
    "所以这个项目要补的不是动画，是「逐帧还原 + 为什么 + 对应哪一行」。",
    # 03
    "产品（1 分钟）\n"
    "四个板块：19 个算法、函数实验室、调度算法、死锁。\n"
    "它们共用同一套播放控制——播放、暂停、上一步、下一步、拖动进度条。\n"
    "首页特意做成索引表格而不是卡片墙，因为算法库更像一本书的目录。",
    # 04
    "核心架构（1 分半）\n"
    "Python 跑完算法，每一步存一份完整快照，前端拿到游标就渲染第 i 帧。\n"
    "这里最关键的设计决定是「全量快照」而不是增量——所以回退是 O(1)，不需要重放算法。\n"
    "所有面板都从同一个 cursor 派生，这是「四者同步」的架构级保证，不是靠人肉对齐。",
    # 05
    "技术难点（2 分钟，重点讲）\n"
    "这是全项目唯一「错了也不报错」的地方：行号错一格，页面照常渲染，只是高亮错了行。\n"
    "所以我没有只做一层。\n"
    "L1 直接从这个调用栈上取行号，行号就是「这一行代码」，不存在第二个来源。\n"
    "L2 源码用 inspect 取，发过去的就是跑过的那段。\n"
    "L3 装饰器会让 co_firstlineno 偏移，用 AST 定位真实 def 行校正。\n"
    "L4 最狠：测试断言每一步指向的那行确实含 tracer 调用，还检查覆盖率——改了代码忘了改调用，测试直接红。\n"
    "L5 前端越界就不高亮，绝不去猜。\n"
    "结论：不是「尽量对齐」，是让错位在结构上不可能发生。",
    # 06
    "演示（1 分钟，现场操作）\n"
    "现场点一下代码面板第 10 行——直接跳到执行它的那一步。\n"
    "这个交互只有行号真的精确才成立。别的可视化站如果行号是手写的，点过去就对不上。\n"
    "另外 URL 里带 items 和 step，可以把「看第 23 步」直接发给别人。",
    # 07
    "函数实验室（1 分钟）\n"
    "这里换了一套记录机制：sys.settrace。\n"
    "好处是演示代码一行都不用改——学生看到的代码就是他平时写的那段，没有插桩。\n"
    "变量直接显示在各自的帧里，因为一个帧本来就是「函数加它的局部变量」，拆成两个面板反而要来回对照。\n"
    "返回时会先停留一帧再出栈，否则返回值一闪而过看不见。",
    # 08
    "调度（1 分钟）\n"
    "同一组输入，四种算法给出四条不同的时间轴。\n"
    "SJF 平均等待 2.0，FCFS 是 6.0——教科书上那句「SJF 平均等待最优」被数据证实了。\n"
    "这里我做了一个取舍：调度没有「正在执行的代码行」，所以我没有硬套算法那套协议，单独设计了 ScheduleState。",
    # 09
    "死锁（1 分钟）\n"
    "两个线程各持一把锁、各等对方那把，等待关系成环。\n"
    "我把等待关系画成了图，环一出现，节点和边全部变红。\n"
    "第二个演示是对照组：统一加锁顺序就不会成环——破坏「循环等待」这一个条件就够了。\n"
    "要注意：执行顺序是我写死的脚本，页面上明确标注了。因为真实线程十次可能只死锁一次，学生看到「这次没事」就学反了。",
    # 10
    "工程质量（1 分钟）\n"
    "三个数字：1869 个后端测试、189 个端到端、139 项视觉审计。\n"
    "重点不是数量，是断言的类型——我断言的是协议，不是「不崩」。\n"
    "比如轮转调度的 Gantt 必须精确等于这个字符串；SJF 的平均等待必须是四种里最低的；每一步指向的源码行必须真的含 tracer 调用。\n"
    "这些断言如果失败，说明算法或记录逻辑真的错了，而不只是跑不通。",
    # 11
    "取舍（1 分钟）\n"
    "这张表是我最想讲的：每个决定都有代价。\n"
    "比如代码展示没用 Monaco，因为单个 chunk 就近 1MB；我自研了一个只读高亮，接口隔离好了，随时可以换。\n"
    "比如图布局交给前端算，因为布局是展示问题，放后端会让 Python 里混进视觉逻辑。",
    # 12
    "收尾（30 秒 + 答疑）\n"
    "诚实说三件做不到的事，因为面试和答辩都会被追问。\n"
    "代码面板暴露了 trace 调用——因为高亮必须指向真正执行的那一行，去掉需要 AST 改写，是独立的技术债。\n"
    "调度和死锁没有代码同步，因为它们本来就没有「正在执行的代码行」。\n"
    "线程并发和 IPC 没做，原因是真实调度不确定、教学需要编排。\n"
    "最后一句：25 个算法、4 个板块、1869 个测试，每一行我都讲得清它为什么在那里。",
]

for index, slide in enumerate(prs.slides):
    if index < len(NOTES):
        slide.notes_slide.notes_text_frame.text = NOTES[index]

prs.save(OUT)
print(f"saved: {OUT}  ({OUT.stat().st_size // 1024} KB)  slides={len(prs.slides)}")