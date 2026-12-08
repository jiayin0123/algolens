"""生成 AlgoLens 答辩 PPT（产品体验版）。

这一版的重心从「技术实现」挪到「用户体验」：
先讲清楚网站结构和一次完整的操作，再逐个拆解四个交互，
架构原理压到最后用一页说完。

设计沿用项目自己的设计系统（暖纸白底 + 单一冷强调 + 发丝线）。
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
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
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    for attr in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(frame, attr, 0)

    for index, line in enumerate(value.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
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
    text(slide, value.upper(), left=MARGIN, top=0.5, width=CONTENT_W, height=0.25, size=10.5, color=INK3)


def title(slide, value: str, *, size: float = 30):
    text(slide, value, left=MARGIN, top=0.82, width=CONTENT_W, height=0.9,
         size=size, color=INK, bold=True, line_spacing=1.2)


def page_number(slide, index: int, total: int):
    text(slide, f"{index:02d}", left=SLIDE_W - MARGIN - 0.6, top=SLIDE_H - 0.58,
         width=0.6, height=0.3, size=10, color=INK3, font=MONO, align=PP_ALIGN.RIGHT)
    text(slide, f"AlgoLens · {index}/{total}", left=MARGIN, top=SLIDE_H - 0.58,
         width=4.5, height=0.3, size=10, color=INK3)


def picture(slide, path: Path, *, left: float, top: float, width: float, height: float,
            framed: bool = False) -> tuple[float, float, float, float]:
    """按原比例放进给定框，居中。返回实际绘制区域（供打标注点用）。"""
    with Image.open(path) as image:
        ratio = image.size[0] / image.size[1]

    box_ratio = width / height
    if ratio > box_ratio:
        draw_w, draw_h = width, width / ratio
    else:
        draw_h, draw_w = height, height * ratio
    offset_x = left + (width - draw_w) / 2
    offset_y = top + (height - draw_h) / 2

    if framed:
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(offset_x), Inches(offset_y), Inches(draw_w), Inches(draw_h),
        )
        frame.fill.background()
        frame.line.color.rgb = BORDER
        frame.line.width = Pt(0.75)
        frame.shadow.inherit = False
        frame.adjustments[0] = 0.02

    slide.shapes.add_picture(
        str(path), Inches(offset_x), Inches(offset_y), Inches(draw_w), Inches(draw_h)
    )
    return offset_x, offset_y, draw_w, draw_h


def badge(slide, number: str, *, left: float, top: float, size: float = 0.32,
          color: RGBColor = ACCENT):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.color.rgb = CANVAS
    shape.line.width = Pt(1.5)
    shape.shadow.inherit = False
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER
    run = paragraph.add_run()
    run.text = number
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = CANVAS
    run.font.name = MONO


def bullet_rows(slide, rows, *, left: float, top: float, width: float, gap: float,
                size: float = 12.5, show_rule: bool = True):
    for index, (head, body) in enumerate(rows):
        row_top = top + index * gap
        text(slide, head, left=left, top=row_top, width=width, height=0.3,
             size=size, color=INK, bold=True)
        text(slide, body, left=left, top=row_top + 0.34, width=width, height=0.5,
             size=11, color=INK3, line_spacing=1.5)
        if show_rule:
            rule(slide, top=row_top + gap - 0.16, left=left, width=width)


TOTAL = 13
LAYOUT = json.loads((ASSETS / "layout.json").read_text(encoding="utf-8"))


# ── 01 封面 ─────────────────────────────────────────────
slide = new_slide()
text(slide, "PYTHON 课程设计", left=MARGIN, top=1.5, width=CONTENT_W, height=0.3,
     size=11, color=INK3)
text(slide, "AlgoLens", left=MARGIN, top=1.9, width=CONTENT_W, height=1.4,
     size=74, color=INK, bold=True, line_spacing=1.0)
text(slide, "让算法的执行过程可以「回放」", left=MARGIN, top=3.32, width=CONTENT_W,
     height=0.6, size=27, color=ACCENT, bold=True)
text(slide, "代码高亮、可视化、讲解、进度条——四样东西始终对齐在同一步上。\n"
           "不是播放动画，是做了一把能停在任意一步的「放大镜」。",
     left=MARGIN, top=4.2, width=8.6, height=1.0, size=15, color=INK2, line_spacing=1.6)

rule(slide, top=5.66)
text(slide, "25 个算法  ·  11 个函数实验  ·  4 种调度  ·  2 个死锁演示",
     left=MARGIN, top=5.86, width=CONTENT_W, height=0.3, size=11, color=INK3, font=MONO)
text(slide, "Python · FastAPI · React  ·  免安装、免登录，打开就能用",
     left=MARGIN, top=6.2, width=CONTENT_W, height=0.3, size=11, color=INK3)
page_number(slide, 1, TOTAL)


# ── 02 痛点 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "为什么做这个")
title(slide, "看懂结果，不等于看懂过程")

pains = [
    ("讲一遍就过去了", "课堂上老师跑一遍代码，学生回去复盘时已经忘了中间怎么走的。"),
    ("动画只能看，不能停", "常见的排序动画自动播放，想停在某一步看清楚做不到。"),
    ("画面和代码对不上", "动画归动画，代码归代码，看不出「这一刻执行的是哪一行」。"),
    ("换个输入就抓瞎", "背下了流程，但输入一换，说不出它会怎么走。"),
]
for index, (head, body) in enumerate(pains):
    left = MARGIN + (index % 2) * 5.9
    top = 2.25 + (index // 2) * 1.75
    text(slide, f"0{index + 1}", left=left, top=top, width=0.5, height=0.3,
         size=11, color=ACCENT, font=MONO)
    text(slide, head, left=left + 0.55, top=top - 0.02, width=4.9, height=0.32,
         size=15, color=INK, bold=True)
    text(slide, body, left=left + 0.55, top=top + 0.4, width=4.9, height=0.6,
         size=11.5, color=INK3, line_spacing=1.5)

rule(slide, top=6.15, color=ACCENT)
text(slide, "所以做了一个「可以停下来看」的东西：每一步都能停、能退、能解释。",
     left=MARGIN, top=6.35, width=CONTENT_W, height=0.4, size=14, color=INK, bold=True)
page_number(slide, 2, TOTAL)


# ── 03 网站结构 ─────────────────────────────────────────
slide = new_slide()
label(slide, "网站结构")
title(slide, "三个入口，一条主线")

entries = [
    ("算法库", "25 个", ["排序 8 · 查找 2", "数据结构 5 · 图论 7", "分析 3"], ACCENT),
    ("函数实验室", "11 个", ["函数调用 3", "递归 2 · 作用域 2", "引用 2 · 高阶 2"], SUCCESS),
    ("操作系统", "6 个", ["调度算法 4", "死锁演示 2"], RGBColor(0x9A, 0x5B, 0x1E)),
]
for index, (head, count, items, color) in enumerate(entries):
    left = MARGIN + index * 3.95
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.3), Inches(3.55), Inches(3.0)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = SURFACE
    box.line.color.rgb = BORDER
    box.line.width = Pt(0.75)
    box.shadow.inherit = False
    box.adjustments[0] = 0.04

    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(2.3), Inches(0.045), Inches(3.0)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    bar.shadow.inherit = False

    text(slide, head, left=left + 0.35, top=2.55, width=2.4, height=0.4,
         size=17, color=INK, bold=True)
    text(slide, count, left=left + 2.55, top=2.62, width=0.8, height=0.3,
         size=12, color=color, font=MONO, align=PP_ALIGN.RIGHT)
    for row, item in enumerate(items):
        text(slide, item, left=left + 0.35, top=3.15 + row * 0.42, width=2.9, height=0.3,
             size=11.5, color=INK3)

    rule(slide, top=4.62, left=left + 0.35, width=2.85)
    text(slide, "→ 详情页：单步回放", left=left + 0.35, top=4.78, width=3.0, height=0.3,
         size=10.5, color=color)

text(slide, "三个入口的详情页复用同一套播放器、代码面板和交互——"
           "学会一个，另外两个不用重新学。",
     left=MARGIN, top=5.75, width=CONTENT_W, height=0.4, size=13, color=INK2)

text(slide, "顶部导航 · ⌘K 命令面板 · 深浅双主题 · 手机可用",
     left=MARGIN, top=6.35, width=CONTENT_W, height=0.3, size=11, color=INK3, font=MONO)
page_number(slide, 3, TOTAL)


# ── 04 一次完整体验（带标注）───────────────────────────
slide = new_slide()
label(slide, "一次完整体验")
title(slide, "打开一个算法，你会看到这四块", size=28)

img_left, img_top, img_w, img_h = picture(
    slide, ASSETS / "detail-full.png", left=MARGIN, top=1.85, width=7.9, height=4.9,
    framed=True,
)

# 按 layout.json 里的真实坐标打标号（CSS px → 幻灯片英寸）
viz = LAYOUT["viewport"]
regions = LAYOUT["regions"]
factors = (img_w / viz["width"], img_h / viz["height"])

MARKS = [
    ("1", "stage", 0.10),
    ("2", "step", 0.10),
    ("3", "code", 0.10),
    ("4", "playback", 0.10),
]
for number, key, inset in MARKS:
    x, y, w, h = regions[key]
    badge(
        slide, number,
        left=img_left + x * factors[0] + inset,
        top=img_top + y * factors[1] + inset,
    )

legend = [
    ("①", "可视化舞台", "数组、栈、树、图……每一步的状态变化都画在这里"),
    ("②", "步骤注解", "这一步做了什么、为什么这么做"),
    ("③", "代码高亮", "现在执行的就是这一行"),
    ("④", "播放进度条", "播放 / 暂停 / 单步 / 拖动 / 倍速"),
]
for index, (mark, head, body) in enumerate(legend):
    top = 2.05 + index * 1.16
    text(slide, mark, left=9.15, top=top, width=0.4, height=0.32, size=14, color=ACCENT)
    text(slide, head, left=9.55, top=top - 0.02, width=3.0, height=0.32,
         size=13, color=INK, bold=True)
    text(slide, body, left=9.55, top=top + 0.34, width=3.1, height=0.6,
         size=10.5, color=INK3, line_spacing=1.5)

text(slide, "四块内容都由同一个「当前步」驱动，所以永远不会各说各的。",
     left=MARGIN, top=6.72, width=CONTENT_W, height=0.3, size=11.5, color=INK2)
page_number(slide, 4, TOTAL)


# ── 05 代码亮标 ─────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ①")
title(slide, "代码亮标：知道现在跑到哪一行")

picture(slide, ASSETS / "panel-code.png", left=MARGIN, top=1.9, width=5.6, height=4.6,
        framed=True)

intro = "左边这一栏就是代码面板。执行的每一刻，当前行都会被高亮，左边还有一条色条。"
text(slide, intro, left=6.9, top=2.0, width=5.5, height=0.5,
     size=12.5, color=INK2, line_spacing=1.5)

points = [
    ("跟着执行走", "单步、播放、拖动，高亮行都跟着变，不会晚一拍。"),
    ("点行跳转", "点任意一行，直接跳到这一行第一次被执行的那一步。"),
    ("行号不会错", "行号由程序执行时自动读出来，不是手写的常量。"),
]
for index, (head, body) in enumerate(points):
    top = 2.75 + index * 1.15
    text(slide, head, left=6.9, top=top, width=5.4, height=0.3, size=13, color=ACCENT, bold=True)
    text(slide, body, left=6.9, top=top + 0.34, width=5.4, height=0.5,
         size=11, color=INK3, line_spacing=1.5)

box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(6.15),
                             Inches(5.45), Inches(0.72))
box.fill.solid()
box.fill.fore_color.rgb = SURFACE
box.line.color.rgb = BORDER
box.line.width = Pt(0.75)
box.shadow.inherit = False
box.adjustments[0] = 0.12
text(slide, "演示：点代码第 10 行 → 画面直接跳到「交换」那一步",
     left=7.15, top=6.35, width=5.0, height=0.32, size=11.5, color=INK)
page_number(slide, 5, TOTAL)


# ── 06 进度条 ───────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ②")
title(slide, "进度条：能停、能倒、能跳")

picture(slide, ASSETS / "panel-playback.png", left=MARGIN, top=2.05, width=11.6, height=1.45,
        framed=True)

controls = [
    ("播放 / 暂停", "空格"),
    ("上一步 / 下一步", "← →"),
    ("跳到首尾", "Home / End"),
    ("拖到任意一步", "点进度条任意位置"),
    ("调速", "0.5× – 4×"),
]
text(slide, "一条进度条，配五个操作", left=MARGIN, top=3.85, width=CONTENT_W, height=0.34,
     size=14, color=INK, bold=True)
for index, (name, key) in enumerate(controls):
    top = 4.32 + index * 0.44
    text(slide, name, left=MARGIN, top=top, width=2.9, height=0.3, size=12, color=INK2)
    text(slide, key, left=3.85, top=top, width=2.6, height=0.3, size=11.5, color=INK3, font=MONO)

rule(slide, top=6.55, color=ACCENT)
text(slide, "回退不是「重跑一遍」，是直接取第 i 帧——所以拖到任意位置都是瞬间的。",
     left=MARGIN, top=6.72, width=CONTENT_W, height=0.3, size=11.5, color=INK2)
page_number(slide, 6, TOTAL)


# ── 07 代码注解 ─────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ③")
title(slide, "代码注解：每一步都说清「为什么」")

picture(slide, ASSETS / "panel-step.png", left=MARGIN, top=2.0, width=11.6, height=2.35,
        framed=True)

rows = [
    ("说人话", "「比较 a[2] = 8 与 a[3] = 1，顺序不对，交换」——不是只给一个行号。"),
    ("带上下文", "同时给出当前帧、栈深、变量快照，一眼看清这一步改变了什么。"),
    ("能筛选", "「只看交换」把 48 步压到 15 步，讲重点时不用一直按下一步。"),
]
for index, (head, body) in enumerate(rows):
    top = 4.72 + index * 0.72
    text(slide, head, left=MARGIN, top=top, width=1.5, height=0.3, size=12, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 1.55, top=top + 0.01, width=10.0, height=0.32,
         size=11.5, color=INK3)
page_number(slide, 7, TOTAL)


# ── 08 六种可视化形态 ───────────────────────────────────
slide = new_slide()
label(slide, "可视化样例")
title(slide, "六种数据结构，各有各的画法", size=28)

SHAPES = [
    ("shape-array.png", "数组", "柱子高低 = 数值大小"),
    ("shape-stack.png", "栈", "竖向堆叠，栈顶在上"),
    ("shape-queue.png", "队列", "横向排队，队首先出"),
    ("shape-linked.png", "链表", "节点 + 箭头，命名指针"),
    ("shape-tree.png", "树", "横坐标按中序排，天然有序"),
    ("shape-graph.png", "图", "力导向布局，刷新不变"),
]
cell_w, cell_h = 3.62, 1.66
for index, (name, head, note) in enumerate(SHAPES):
    col, row = index % 3, index // 3
    left = MARGIN + col * (cell_w + 0.38)
    top = 1.95 + row * 2.42
    picture(slide, ASSETS / name, left=left, top=top, width=cell_w, height=cell_h,
            framed=True)
    text(slide, head, left=left, top=top + cell_h + 0.14, width=1.4, height=0.28,
         size=12.5, color=INK, bold=True)
    text(slide, note, left=left + 1.15, top=top + cell_h + 0.17, width=2.5, height=0.28,
         size=10, color=INK3)
page_number(slide, 8, TOTAL)


# ── 09 能做什么 ─────────────────────────────────────────
slide = new_slide()
label(slide, "实用性")
title(slide, "你能在这里做什么")

abilities = [
    ("选算法、换输入", "25 个算法任选；数组、目标值、括号串、图都能自己填。"),
    ("单步拆解", "一步一步看，每一步都有高亮、解释和变量快照。"),
    ("跳着看", "拖进度条或点代码行，直接到想看的那一步。"),
    ("对比", "同一组数据下四种调度算法的时间轴并排比较。"),
    ("换个样子讲", "筛选步骤，把 48 步压成 15 步只看关键动作。"),
    ("发给别人", "链接里带着输入和第几步，对方打开就是同一帧。"),
]
for index, (head, body) in enumerate(abilities):
    col, row = index % 2, index // 2
    left = MARGIN + col * 5.9
    top = 2.2 + row * 1.5
    text(slide, head, left=left, top=top, width=5.2, height=0.3, size=14, color=INK, bold=True)
    text(slide, body, left=left, top=top + 0.38, width=5.3, height=0.6,
         size=11, color=INK3, line_spacing=1.5)
    rule(slide, top=top + 1.12, left=left, width=5.2)

text(slide, "免登录 · 免安装 · 深浅主题 · 手机也能开",
     left=MARGIN, top=6.7, width=CONTENT_W, height=0.3, size=11, color=INK3, font=MONO)
page_number(slide, 9, TOTAL)


# ── 10 函数实验室 ───────────────────────────────────────
slide = new_slide()
label(slide, "板块二")
title(slide, "函数实验室：看见调用栈")

picture(slide, ASSETS / "functions.png", left=MARGIN, top=2.0, width=6.6, height=4.3,
        framed=True)

text(slide, "11 个实验 · 5 个主题", left=7.85, top=2.05, width=4.4, height=0.32,
     size=13, color=ACCENT, bold=True)
points = [
    ("递归最直观", "同一个函数在栈上叠四层，基线条件一到就开始逐层返回。"),
    ("变量就在帧里", "每个帧显示自己的局部变量，不用来回对照。"),
    ("演示代码不用改", "直接读真实的执行过程，不是预先编排的脚本。"),
]
for index, (head, body) in enumerate(points):
    top = 2.62 + index * 1.28
    text(slide, head, left=7.85, top=top, width=4.3, height=0.3, size=12.5, color=INK, bold=True)
    text(slide, body, left=7.85, top=top + 0.36, width=4.4, height=0.62,
         size=10.5, color=INK3, line_spacing=1.5)

text(slide, "函数调用 · 递归 · 变量作用域 · 对象引用 · 高阶函数",
     left=7.85, top=6.5, width=4.5, height=0.3, size=10, color=INK3)
page_number(slide, 10, TOTAL)


# ── 11 操作系统 ─────────────────────────────────────────
slide = new_slide()
label(slide, "板块三")
title(slide, "不只算法：调度与死锁", size=28)

picture(slide, ASSETS / "scheduling.png", left=MARGIN, top=1.95, width=5.6, height=3.5,
        framed=True)
text(slide, "调度算法", left=MARGIN, top=5.55, width=4.0, height=0.3, size=13, color=INK, bold=True)
text(slide, "同一组进程，四种排队方式并排对比。\nSJF 平均等待 2.0，FCFS 是 6.0。",
     left=MARGIN, top=5.92, width=5.6, height=0.7, size=11, color=INK3, line_spacing=1.5)

picture(slide, ASSETS / "deadlock.png", left=7.0, top=1.95, width=5.5, height=3.5,
        framed=True)
text(slide, "死锁", left=7.0, top=5.55, width=4.0, height=0.3, size=13, color=INK, bold=True)
text(slide, "两个线程各持一把锁、各等对方那把。\n等待关系一成环，谁也无法推进。",
     left=7.0, top=5.92, width=5.5, height=0.7, size=11, color=INK3, line_spacing=1.5)
page_number(slide, 11, TOTAL)


# ── 12 技术架构（一页）──────────────────────────────────
slide = new_slide()
label(slide, "怎么实现的")
title(slide, "一页说完：它是怎么跑起来的")

steps = [
    ("Python 真实执行", "跑的就是那段算法"),
    ("每一步存一份快照", "当前状态整份记下来"),
    ("前端按游标渲染", "第 i 帧就画第 i 份"),
]
for index, (head, body) in enumerate(steps):
    left = MARGIN + index * 3.9
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.25), Inches(3.1), Inches(1.2)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = SURFACE
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    shape.adjustments[0] = 0.06
    text(slide, head, left=left + 0.28, top=2.43, width=2.6, height=0.34,
         size=13.5, color=INK, bold=True)
    text(slide, body, left=left + 0.28, top=2.82, width=2.6, height=0.34,
         size=10.5, color=INK3)

for index in range(2):
    text(slide, "→", left=MARGIN + 3.2 + index * 3.9, top=2.68, width=0.6, height=0.4,
         size=19, color=INK3, font=MONO)

rows = [
    ("为什么能随便退回", "每一步都是完整快照，退回去不用重算。"),
    ("为什么代码不会错行", "行号是执行时自动读的，不是写死的常量。"),
    ("前端管什么", "只管画，不做任何算法推断。"),
]
for index, (head, body) in enumerate(rows):
    top = 3.95 + index * 0.72
    text(slide, head, left=MARGIN, top=top, width=3.3, height=0.3, size=12, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 3.5, top=top + 0.01, width=8.0, height=0.3,
         size=11.5, color=INK3)

rule(slide, top=6.3)
text(slide, "1956 个后端测试  ·  200 个端到端测试  ·  139 项视觉审计",
     left=MARGIN, top=6.48, width=CONTENT_W, height=0.3, size=11.5, color=INK, font=MONO)
page_number(slide, 12, TOTAL)


# ── 13 收尾 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "总结")
title(slide, "做到了什么，还差什么")

text(slide, "已经能用", left=MARGIN, top=2.1, width=5.2, height=0.3,
     size=13, color=SUCCESS, bold=True)
for index, item in enumerate([
    "25 个算法，六种可视化形态",
    "11 个函数实验，5 个主题",
    "调度对比 + 死锁演示",
    "单步 / 回退 / 跳转 / 筛选 / 分享",
]):
    text(slide, f"— {item}", left=MARGIN, top=2.52 + index * 0.46, width=5.2, height=0.3,
         size=11.5, color=INK2)

text(slide, "还差什么", left=7.0, top=2.1, width=5.2, height=0.3,
     size=13, color=DANGER, bold=True)
for index, item in enumerate([
    "用户写自己的算法（需要沙箱）",
    "面向对象方法的帧展示",
    "线程并发与进程通信",
    "动态规划（需要矩阵形态）",
]):
    text(slide, f"— {item}", left=7.0, top=2.52 + index * 0.46, width=5.4, height=0.3,
         size=11.5, color=INK2)

rule(slide, top=5.0, color=ACCENT)
text(slide, "它不是一个「演示动画」的集合，\n而是一把能停在任意一步、并解释给你听的放大镜。",
     left=MARGIN, top=5.2, width=CONTENT_W, height=0.9, size=17, color=INK, bold=True,
     line_spacing=1.6)
text(slide, "开源地址  github.com/jiayin0123/algolens     在线体验  algolens-8xzl.onrender.com",
     left=MARGIN, top=6.35, width=CONTENT_W, height=0.3, size=10.5, color=INK3, font=MONO)
page_number(slide, 13, TOTAL)


OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"saved: {OUT}  ({OUT.stat().st_size // 1024} KB)  slides={len(prs.slides)}")