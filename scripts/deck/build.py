"""生成 AlgoLens 答辩 PPT（产品体验版 · 19 页 · 字号加大）。

重心：先讲清楚网站结构和一次完整的操作，再逐个拆解四个交互，
然后两个实验室；实现原理放在最后三页，讲「看得懂的原理」而不是术语。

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
OUT = ROOT / "docs" / "AlgoLens-刘家印-2510110499.pptx"

# ── 设计 token ─────────────────────────────────────────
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
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = CANVAS
    return slide


def text(slide, value, *, left, top, width, height, size=18, color=INK, bold=False,
         font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.35):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    for attr in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(frame, attr, 0)

    for index, line in enumerate(str(value).split("\n")):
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


def rule(slide, *, top, left=MARGIN, width=CONTENT_W, color=BORDER):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top),
                                  Inches(width), Emu(9525))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    line.shadow.inherit = False
    return line


def label(slide, value):
    text(slide, value.upper(), left=MARGIN, top=0.46, width=CONTENT_W, height=0.28,
         size=12, color=INK3)


def title(slide, value, *, size=34):
    text(slide, value, left=MARGIN, top=0.8, width=CONTENT_W, height=0.9,
         size=size, color=INK, bold=True, line_spacing=1.2)


def page_number(slide, index, total):
    text(slide, f"{index:02d}", left=SLIDE_W - MARGIN - 0.6, top=SLIDE_H - 0.56,
         width=0.6, height=0.3, size=11, color=INK3, font=MONO, align=PP_ALIGN.RIGHT)


def picture(slide, path, *, left, top, width, height, framed=False):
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
        frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(offset_x),
                                       Inches(offset_y), Inches(draw_w), Inches(draw_h))
        frame.fill.background()
        frame.line.color.rgb = BORDER
        frame.line.width = Pt(0.75)
        frame.shadow.inherit = False
        frame.adjustments[0] = 0.02

    slide.shapes.add_picture(str(path), Inches(offset_x), Inches(offset_y),
                             Inches(draw_w), Inches(draw_h))
    return offset_x, offset_y, draw_w, draw_h


def badge(slide, number, *, left, top, size=0.34, color=ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top),
                                   Inches(size), Inches(size))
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
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = CANVAS
    run.font.name = MONO


def card(slide, *, left, top, width, height, accent=None):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                                 Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = SURFACE
    box.line.color.rgb = BORDER
    box.line.width = Pt(0.75)
    box.shadow.inherit = False
    box.adjustments[0] = 0.05
    if accent is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top),
                                     Inches(0.045), Inches(height))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
        bar.shadow.inherit = False
    return box


TOTAL = 19
LAYOUT = json.loads((ASSETS / "layout.json").read_text(encoding="utf-8"))


# ── 01 封面 ─────────────────────────────────────────────
slide = new_slide()
text(slide, "PYTHON 课程设计", left=MARGIN, top=1.45, width=CONTENT_W, height=0.32,
     size=13, color=INK3)
text(slide, "刘家印　·　2026 年 12 月 8 日", left=SLIDE_W - MARGIN - 3.6, top=1.45,
     width=3.6, height=0.32, size=13, color=INK3, align=PP_ALIGN.RIGHT)
text(slide, "AlgoLens", left=MARGIN, top=1.85, width=CONTENT_W, height=1.4,
     size=76, color=INK, bold=True, line_spacing=1.0)
text(slide, "让算法的执行过程可以「回放」", left=MARGIN, top=3.3, width=CONTENT_W,
     height=0.62, size=29, color=ACCENT, bold=True)
text(slide, "算法库把每一步看清楚，自定义代码区让你写自己的代码、当场回放。\n"
           "从「看懂」到「写出来」——这是一个能停、能改、能验证的算法练习场。",
     left=MARGIN, top=4.2, width=9.6, height=1.0, size=16.5, color=INK2, line_spacing=1.6)

rule(slide, top=5.66)
text(slide, "25 个算法  ·  11 个函数实验  ·  4 种调度  ·  1 个自定义代码区",
     left=MARGIN, top=5.86, width=CONTENT_W, height=0.34, size=13, color=INK3, font=MONO)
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
    left = MARGIN + (index % 2) * 5.95
    top = 2.15 + (index // 2) * 1.62
    text(slide, f"0{index + 1}", left=left, top=top, width=0.55, height=0.32,
         size=12, color=ACCENT, font=MONO)
    text(slide, head, left=left + 0.62, top=top - 0.03, width=4.9, height=0.34,
         size=17, color=INK, bold=True)
    text(slide, body, left=left + 0.62, top=top + 0.42, width=4.9, height=0.56,
         size=13, color=INK3, line_spacing=1.5)

# 面向谁：这一页顺带把受众说清楚
rule(slide, top=5.15)
text(slide, "这个项目面向谁", left=MARGIN, top=5.28, width=4.0, height=0.32,
     size=12, color=INK3)
audience = [
    ("课程学生", "数据结构与算法课，边看边学"),
    ("求职面试", "面试前快速过一遍流程"),
    ("课堂教学", "投屏演示，随时停下讲解"),
]
for index, (head, body) in enumerate(audience):
    left = MARGIN + index * 3.95
    text(slide, head, left=left, top=5.68, width=2.8, height=0.32,
         size=14, color=ACCENT, bold=True)
    text(slide, body, left=left, top=6.04, width=3.4, height=0.32,
         size=11, color=INK3)

rule(slide, top=6.42, color=ACCENT)
text(slide, "所以做了一个「可以停下来看」的东西：每一步都能停、能退、能解释。",
     left=MARGIN, top=6.54, width=CONTENT_W, height=0.34, size=15, color=INK, bold=True)
page_number(slide, 2, TOTAL)


# ── 03 网站结构 ─────────────────────────────────────────
slide = new_slide()
label(slide, "网站结构")
title(slide, "四个入口，一条主线")

entries = [
    ("算法库", "25 个", ["排序 8 · 查找 2", "数据结构 5 · 图论 7", "分析 3"], ACCENT,
     "→ 详情页：单步回放"),
    ("自定义代码区", "1 个", ["写自己的 Python", "自动变图 · 卫星卡", "粘贴源码可跑"], ACCENT,
     "→ 写代码：逐帧回放"),
    ("函数实验室", "11 个", ["函数调用 3", "递归 2 · 作用域 2", "引用 2 · 高阶 2"], SUCCESS,
     "→ 详情页：看调用栈"),
    ("进程管理", "6 个", ["进程与线程", "调度算法 4", "死锁演示 2"],
     RGBColor(0x9A, 0x5B, 0x1E), "→ 详情页：调度 / 死锁"),
]
for index, (head, count, items, color, tail) in enumerate(entries):
    left = MARGIN + index * 2.98
    card(slide, left=left, top=2.25, width=2.65, height=3.15, accent=color)
    text(slide, head, left=left + 0.3, top=2.5, width=1.45, height=0.42,
         size=16.5, color=INK, bold=True)
    text(slide, count, left=left + 1.78, top=2.58, width=0.58, height=0.32,
         size=11.5, color=color, font=MONO, align=PP_ALIGN.RIGHT)
    for row, item in enumerate(items):
        text(slide, item, left=left + 0.3, top=3.15 + row * 0.46, width=2.05, height=0.32,
             size=11.5, color=INK3)
    rule(slide, top=4.68, left=left + 0.3, width=2.05)
    text(slide, tail, left=left + 0.3, top=4.84, width=2.1, height=0.32,
         size=10.5, color=color)

text(slide, "四个入口复用同一套播放器、代码面板和交互——"
           "学会一个，另外三个不用重新学。",
     left=MARGIN, top=5.72, width=CONTENT_W, height=0.42, size=15, color=INK2)
text(slide, "顶部导航 · ⌘K 命令面板 · 深浅双主题 · 手机可用",
     left=MARGIN, top=6.4, width=CONTENT_W, height=0.32, size=12, color=INK3, font=MONO)
page_number(slide, 3, TOTAL)


# ── 04 一次完整体验（带标注）───────────────────────────
slide = new_slide()
label(slide, "一次完整体验")
title(slide, "打开一个算法，你会看到这四块", size=30)

img_left, img_top, img_w, img_h = picture(
    slide, ASSETS / "detail-full.png", left=MARGIN, top=1.78, width=7.75, height=4.95,
    framed=True,
)
viz = LAYOUT["viewport"]
regions = LAYOUT["regions"]
fx, fy = img_w / viz["width"], img_h / viz["height"]
for number, key in (("1", "stage"), ("2", "step"), ("3", "code"), ("4", "playback")):
    x, y, _, _ = regions[key]
    badge(slide, number, left=img_left + x * fx + 0.1, top=img_top + y * fy + 0.1)

legend = [
    ("①", "可视化舞台", "数组、栈、树、图……每一步的状态变化都画在这里"),
    ("②", "步骤注解", "这一步做了什么、为什么这么做"),
    ("③", "代码高亮", "现在执行的就是这一行"),
    ("④", "播放进度条", "播放 / 暂停 / 单步 / 拖动 / 倍速"),
]
for index, (mark, head, body) in enumerate(legend):
    top = 1.95 + index * 1.18
    text(slide, mark, left=9.0, top=top, width=0.42, height=0.34, size=15, color=ACCENT)
    text(slide, head, left=9.42, top=top - 0.02, width=3.1, height=0.34,
         size=14.5, color=INK, bold=True)
    text(slide, body, left=9.42, top=top + 0.36, width=3.2, height=0.6,
         size=11.5, color=INK3, line_spacing=1.5)

text(slide, "四块内容都由同一个「当前步」驱动，所以永远不会各说各的。",
     left=MARGIN, top=6.56, width=CONTENT_W, height=0.3, size=13, color=INK2)
page_number(slide, 4, TOTAL)


# ── 05 代码亮标 ─────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ①")
title(slide, "代码亮标：知道现在跑到哪一行")

picture(slide, ASSETS / "panel-code.png", left=MARGIN, top=1.85, width=5.5, height=4.55,
        framed=True)

text(slide, "左边这一栏就是代码面板。执行的每一刻，当前行都会被高亮，"
           "左边还有一条色条，随时知道「跑到哪了」。",
     left=6.75, top=1.95, width=5.65, height=0.7, size=13.5, color=INK2, line_spacing=1.55)

points = [
    ("跟着执行走", "单步、播放、拖动，高亮行都跟着变，不会晚一拍。"),
    ("点行跳转", "点任意一行，直接跳到这一行第一次被执行的那一步。"),
    ("行号不会错", "行号由程序执行时自动读出来，不是手写的常量。"),
]
for index, (head, body) in enumerate(points):
    top = 2.95 + index * 1.18
    text(slide, head, left=6.75, top=top, width=5.5, height=0.32,
         size=14.5, color=ACCENT, bold=True)
    text(slide, body, left=6.75, top=top + 0.36, width=5.6, height=0.5,
         size=12, color=INK3, line_spacing=1.5)

card(slide, left=6.75, top=6.12, width=5.62, height=0.76)
text(slide, "演示：点代码第 10 行 → 画面直接跳到「交换」那一步",
     left=7.0, top=6.32, width=5.2, height=0.34, size=12.5, color=INK)
page_number(slide, 5, TOTAL)


# ── 06 进度条 ───────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ②")
title(slide, "进度条：随时停在关键的那一步")

picture(slide, ASSETS / "panel-playback.png", left=MARGIN, top=2.0, width=11.6, height=1.5,
        framed=True)

text(slide, "一条进度条，配五个操作", left=MARGIN, top=3.8, width=CONTENT_W, height=0.36,
     size=16, color=INK, bold=True)
controls = [
    ("播放 / 暂停", "空格"),
    ("上一步 / 下一步", "← →"),
    ("跳到首尾", "Home / End"),
    ("拖到任意一步", "点进度条任意位置"),
    ("调速", "0.5× – 4×"),
]
for index, (name, key) in enumerate(controls):
    top = 4.3 + index * 0.44
    text(slide, name, left=MARGIN, top=top, width=3.0, height=0.32, size=13.5, color=INK2)
    text(slide, key, left=4.0, top=top, width=3.2, height=0.32, size=13, color=INK3, font=MONO)

rule(slide, top=6.5, color=ACCENT)
text(slide, "回退不是「重跑一遍」，是直接取第 i 帧——所以拖到任意位置都是瞬间的。",
     left=MARGIN, top=6.56, width=CONTENT_W, height=0.32, size=13, color=INK2)
page_number(slide, 6, TOTAL)


# ── 07 代码注解 ─────────────────────────────────────────
slide = new_slide()
label(slide, "交互 ③")
title(slide, "代码注解：每一步都说清「为什么」")

picture(slide, ASSETS / "panel-step.png", left=MARGIN, top=1.95, width=11.6, height=2.45,
        framed=True)

rows = [
    ("说人话", "「比较 a[2] = 8 与 a[3] = 1，顺序不对，交换」——不是只给一个行号。"),
    ("带上下文", "同时给出当前帧、栈深、变量快照，一眼看清这一步改变了什么。"),
    ("能筛选", "「只看交换」把 48 步压到 15 步，讲重点时不用一直按下一步。"),
]
for index, (head, body) in enumerate(rows):
    top = 4.78 + index * 0.74
    text(slide, head, left=MARGIN, top=top, width=1.6, height=0.32,
         size=13.5, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 1.7, top=top + 0.01, width=9.9, height=0.34,
         size=12.5, color=INK3)
page_number(slide, 7, TOTAL)


# ── 08 九种可视化形态 ───────────────────────────────────
slide = new_slide()
label(slide, "可视化样例")
title(slide, "九种数据结构，各有各的画法", size=30)

SHAPES = [
    ("shape-array.png", "数组", "柱子高低 = 数值大小"),
    ("shape-stack.png", "栈", "竖向堆叠，栈顶在上"),
    ("shape-queue.png", "队列", "横向排队，队首先出"),
    ("shape-linked.png", "链表", "节点 + 箭头，命名指针"),
    ("shape-tree.png", "树", "中序排列，天然有序"),
    ("shape-graph.png", "图", "力导向布局，刷新不变"),
]
cell_w, cell_h = 3.6, 1.62
for index, (name, head, note) in enumerate(SHAPES):
    col, row = index % 3, index // 3
    left = MARGIN + col * (cell_w + 0.4)
    top = 1.9 + row * 2.45
    picture(slide, ASSETS / name, left=left, top=top, width=cell_w, height=cell_h,
            framed=True)
    text(slide, head, left=left, top=top + cell_h + 0.16, width=1.2, height=0.3,
         size=14, color=INK, bold=True)
    text(slide, note, left=left + 1.05, top=top + cell_h + 0.19, width=2.55, height=0.3,
         size=11, color=INK3)
text(slide, "图中是六种常用形态；矩阵、集合、字符串在自定义代码区里自动识别。",
     left=MARGIN, top=6.62, width=CONTENT_W, height=0.28, size=11, color=INK3)
page_number(slide, 8, TOTAL)


# ── 09 能做什么 ─────────────────────────────────────────
slide = new_slide()
label(slide, "实用性")
title(slide, "你能在这里做什么")

abilities = [
    ("选算法、写代码", "25 个算法任选；也能在自定义代码区写自己的 Python，自动变图。"),
    ("单步拆解", "一步一步看，每一步都有高亮、解释和变量快照。"),
    ("跳着看", "拖进度条或点代码行，直接到想看的那一步。"),
    ("对比", "同一组数据下四种调度算法的时间轴并排比较。"),
    ("换个样子讲", "筛选步骤，把 48 步压成 15 步只看关键动作。"),
    ("发给别人", "链接里带着输入和第几步，对方打开就是同一帧。"),
]
for index, (head, body) in enumerate(abilities):
    col, row = index % 2, index // 2
    left = MARGIN + col * 5.95
    top = 2.25 + row * 1.5
    text(slide, head, left=left, top=top, width=5.2, height=0.32,
         size=16, color=INK, bold=True)
    text(slide, body, left=left, top=top + 0.4, width=5.3, height=0.6,
         size=12.5, color=INK3, line_spacing=1.5)
    rule(slide, top=top + 1.14, left=left, width=5.2)

text(slide, "免登录 · 免安装 · 深浅主题 · 手机也能开",
     left=MARGIN, top=6.6, width=CONTENT_W, height=0.32, size=12, color=INK3, font=MONO)
page_number(slide, 9, TOTAL)


# ── 10 自定义代码区 ────────────────────────────────────
slide = new_slide()
label(slide, "板块二")
title(slide, "自定义代码区：学完算法，马上在这里写一遍", size=28)

picture(slide, ASSETS / "playground.png", left=MARGIN, top=1.9, width=7.35, height=4.25,
        framed=True)

text(slide, "学完算法，马上在这里写一遍。\n"
           "列表、图、树、队列、集合……值怎么变，舞台就怎么画。",
     left=8.55, top=1.95, width=3.9, height=0.72, size=12, color=INK2, line_spacing=1.5)

points = [
    ("学完就练", "算法库看完冒泡、BFS，\n直接在这里写一遍、逐帧回看。"),
    ("自动变图", "列表、二维表、图、树、队列、集合、\n字符串、对象自动识别；主舞台 + 卫星卡。"),
    ("粘贴源码", "算法库里的 trace.* 埋点自动翻译成\n比较 / 交换 / 基准 / 区间高亮。"),
    ("有护栏", "子进程执行，步数、超时、内存、\n导入白名单、限流；死循环会停住。"),
]
for index, (head, body) in enumerate(points):
    top = 2.75 + index * 0.86
    text(slide, head, left=8.55, top=top, width=3.9, height=0.28,
         size=13.5, color=ACCENT, bold=True)
    text(slide, body, left=8.55, top=top + 0.32, width=3.9, height=0.5,
         size=10.8, color=INK3, line_spacing=1.4)

text(slide, "教学闭环：在算法库看懂 → 到自定义代码区亲手写 → 逐帧验证自己的想法。",
     left=MARGIN, top=6.45, width=CONTENT_W, height=0.32, size=13, color=INK2)
page_number(slide, 10, TOTAL)


# ── 11 函数实验室 ───────────────────────────────────────
slide = new_slide()
label(slide, "板块三")
title(slide, "函数实验室：看见调用栈")

picture(slide, ASSETS / "functions.png", left=MARGIN, top=1.95, width=6.5, height=4.35,
        framed=True)

text(slide, "11 个实验 · 5 个主题", left=7.7, top=2.0, width=4.6, height=0.34,
     size=14.5, color=ACCENT, bold=True)
points = [
    ("递归最直观", "同一个函数在栈上叠四层，基线条件一到就开始逐层返回。"),
    ("变量就在帧里", "每个帧显示自己的局部变量，不用来回对照。"),
    ("演示代码不用改", "直接读真实的执行过程，不是预先编排的脚本。"),
]
for index, (head, body) in enumerate(points):
    top = 2.6 + index * 1.3
    text(slide, head, left=7.7, top=top, width=4.4, height=0.32,
         size=14, color=INK, bold=True)
    text(slide, body, left=7.7, top=top + 0.38, width=4.5, height=0.62,
         size=11.5, color=INK3, line_spacing=1.5)

text(slide, "函数调用 · 递归 · 变量作用域 · 对象引用 · 高阶函数",
     left=7.7, top=6.55, width=4.6, height=0.32, size=11, color=INK3)
page_number(slide, 11, TOTAL)


# ── 12 进程管理 · 进程与线程 ────────────────────────────
slide = new_slide()
label(slide, "板块四")
title(slide, "进程管理：先分清进程和线程", size=30)

picture(slide, ASSETS / "pm-compare.png", left=MARGIN, top=1.95, width=11.6, height=3.95,
        framed=True)

text(slide, "这个板块里，调度用进程，死锁用线程。不是前后不一致，"
           "是两个问题各自最合适的模型——",
     left=MARGIN, top=5.94, width=CONTENT_W, height=0.3, size=13, color=INK)

cols = [
    ("调度 = 进程", "教材原题（FCFS / SJF / 时间片轮转）排队的都是进程"),
    ("死锁 = 线程", "锁天然存在于共享地址空间里，用线程讲最自然"),
]
for index, (head, body) in enumerate(cols):
    top = 6.3 + index * 0.31
    text(slide, head, left=MARGIN, top=top, width=1.7, height=0.28,
         size=11.5, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 1.78, top=top + 0.01, width=8.6, height=0.28,
         size=11, color=INK3)
page_number(slide, 12, TOTAL)


# ── 13 进程管理 · 调度与死锁 ────────────────────────────
slide = new_slide()
label(slide, "板块四")
title(slide, "调度与死锁：两个可回放的实验", size=30)

picture(slide, ASSETS / "scheduling.png", left=MARGIN, top=1.9, width=5.55, height=3.6,
        framed=True)
text(slide, "调度算法", left=MARGIN, top=5.62, width=4.2, height=0.32,
     size=15, color=INK, bold=True)
text(slide, "同一组进程，四种排队方式并排对比。\nSJF 平均等待 2.0，FCFS 是 6.0。",
     left=MARGIN, top=6.02, width=5.6, height=0.72, size=12, color=INK3, line_spacing=1.5)

picture(slide, ASSETS / "deadlock.png", left=6.95, top=1.9, width=5.55, height=3.6,
        framed=True)
text(slide, "死锁", left=6.95, top=5.62, width=4.2, height=0.32,
     size=15, color=INK, bold=True)
text(slide, "两个线程各持一把锁、各等对方那把。\n等待关系一成环，谁也无法推进。",
     left=6.95, top=6.02, width=5.6, height=0.72, size=12, color=INK3, line_spacing=1.5)
page_number(slide, 13, TOTAL)


# ── 14 数据怎么流 ───────────────────────────────────────
slide = new_slide()
label(slide, "怎么实现的 ①")
title(slide, "数据是怎么流过来的")

steps = [
    ("Python 真实执行", "跑的就是那段算法"),
    ("每一步存一份快照", "当前状态整份记下来"),
    ("前端按游标渲染", "第 i 帧就画第 i 份"),
]
for index, (head, body) in enumerate(steps):
    left = MARGIN + index * 3.9
    card(slide, left=left, top=2.15, width=3.1, height=1.25)
    text(slide, head, left=left + 0.28, top=2.34, width=2.6, height=0.36,
         size=14.5, color=INK, bold=True)
    text(slide, body, left=left + 0.28, top=2.75, width=2.6, height=0.36,
         size=11.5, color=INK3)

for index in range(2):
    text(slide, "→", left=MARGIN + 3.2 + index * 3.9, top=2.6, width=0.6, height=0.4,
         size=21, color=INK3, font=MONO)

text(slide, "每一帧长这样", left=MARGIN, top=3.85, width=4.0, height=0.34,
     size=13, color=INK3)
fields = [
    ("step", "第几步"),
    ("event_type", "这一步是什么动作（比较 / 交换 / 调用 / 返回…）"),
    ("code_line", "对应代码的哪一行"),
    ("state", "当前完整状态（九种形态之一）"),
    ("description", "给这一帧配的一句人话"),
]
for index, (name, desc) in enumerate(fields):
    top = 4.32 + index * 0.44
    text(slide, name, left=MARGIN, top=top, width=1.9, height=0.3,
         size=12, color=ACCENT, font=MONO)
    text(slide, desc, left=MARGIN + 2.0, top=top + 0.01, width=9.4, height=0.3,
         size=12, color=INK3)
page_number(slide, 14, TOTAL)



# ── 15 自定义代码区：原理 ───────────────────────────────
slide = new_slide()
label(slide, "怎么实现的 ②")
title(slide, "自定义代码区：用户代码怎么逐帧跑起来", size=30)

flow = [
    ("提交代码", "POST /playground/run"),
    ("子进程", "compile + exec"),
    ("settrace", "逐行记快照"),
    ("值→图", "推断 + 多视图"),
    ("前端回放", "同一套播放器"),
]
for index, (head, body) in enumerate(flow):
    left = MARGIN + index * 2.38
    card(slide, left=left, top=1.9, width=2.05, height=1.2)
    text(slide, head, left=left + 0.22, top=2.05, width=1.6, height=0.32,
         size=13, color=INK, bold=True)
    text(slide, body, left=left + 0.22, top=2.45, width=1.62, height=0.55,
         size=9.5, color=INK3, line_spacing=1.35)
    if index < len(flow) - 1:
        text(slide, "→", left=left + 2.1, top=2.3, width=0.24, height=0.36,
             size=18, color=INK3, font=MONO)

card(slide, left=MARGIN, top=3.35, width=5.6, height=2.7)
text(slide, "为什么必须是子进程", left=MARGIN + 0.3, top=3.5, width=5.0, height=0.32,
     size=13.5, color=ACCENT, bold=True)
safety = [
    "用户代码会写 while True；settrace 只能停在 Python 层",
    "超时 / 内存上限 / 进程崩溃，都只影响这次执行",
    "步数用尽或超时 → 抛 BaseException，except Exception 吞不掉",
    "import 白名单 + print 重定向 + 并发限流",
]
for index, item in enumerate(safety):
    top = 3.94 + index * 0.5
    text(slide, f"·  {item}", left=MARGIN + 0.3, top=top, width=5.0, height=0.42,
         size=10.5, color=INK3, line_spacing=1.35)

card(slide, left=6.8, top=3.35, width=5.5, height=2.7)
text(slide, "值怎么变成图", left=6.8 + 0.3, top=3.5, width=4.8, height=0.32,
     size=13.5, color=ACCENT, bold=True)
inference = [
    "静态线索：deque / append+pop / pop(0) / set.add / children",
    "运行时类型：deque → 队列、set → 集合、str → 字符格",
    "值形状：list → 柱状图、list[list] → 矩阵、邻接表 → 图、left/right → 树",
    "最多 4 个候选：主舞台 + 卫星卡，点一下切换",
]
for index, item in enumerate(inference):
    top = 3.94 + index * 0.5
    text(slide, f"·  {item}", left=6.8 + 0.3, top=top, width=4.9, height=0.42,
         size=10.5, color=INK3, line_spacing=1.35)

text(slide, "用户代码不写任何埋点；只有函数定义时自动拿默认数据跑一次。每帧仍是完整快照，回退和算法库一样是 O(1)。",
     left=MARGIN, top=6.42, width=CONTENT_W, height=0.3, size=11, color=INK2)
page_number(slide, 15, TOTAL)


# ── 16 后端怎么记下每一步 ───────────────────────────────
slide = new_slide()
label(slide, "怎么实现的 ③")
title(slide, "后端是怎么记下每一步的")

# 左：一段真实的算法代码
card(slide, left=MARGIN, top=1.85, width=6.0, height=3.05)
text(slide, "bubble_sort", left=MARGIN + 0.32, top=1.98, width=3.0, height=0.28,
     size=11, color=INK3, font=MONO)
code_lines = [
    ("def bubble_sort(items, trace):", INK),
    ('    trace.init("开始排序", n=len(items))', ACCENT),
    ("", INK),
    ("    for i in range(len(items) - 1):", INK),
    ("        for j in range(len(items) - 1 - i):", INK),
    ("            trace.compare(items, j, j + 1)", ACCENT),
    ("", INK),
    ("            if items[j] > items[j + 1]:", INK),
    ("                items[j], items[j + 1] = items[j + 1], items[j]", INK),
    ("                trace.swap(items, j, j + 1)", ACCENT),
]
for index, (line, color) in enumerate(code_lines):
    text(slide, line or " ", left=MARGIN + 0.32, top=2.28 + index * 0.235,
         width=5.4, height=0.24, size=10.5, color=color, font=MONO)

# 右：记录函数被调用时做三件事
text(slide, "记录函数被调用时，做三件事", left=7.15, top=1.9, width=5.3, height=0.32,
     size=14, color=INK, bold=True)
triplet = [
    ("①", "读行号", "从调用栈读出「现在是第几行」"),
    ("②", "整份复制", "当前数组、变量、已排序范围，全部拷一份"),
    ("③", "追加", "作为新的一帧放进 steps 数组"),
]
for index, (mark, head, body) in enumerate(triplet):
    top = 2.35 + index * 0.85
    text(slide, mark, left=7.15, top=top, width=0.4, height=0.32,
         size=13, color=ACCENT, bold=True)
    text(slide, head, left=7.6, top=top - 0.02, width=1.6, height=0.32,
         size=13, color=INK, bold=True)
    text(slide, body, left=9.3, top=top + 0.01, width=3.2, height=0.55,
         size=11, color=INK3, line_spacing=1.45)

text(slide, "跑完，一个 48 帧的数组就出来了。", left=7.15, top=4.72, width=5.3, height=0.3,
     size=12, color=INK2)

# 下：完整快照 vs 存变化
rule(slide, top=5.1)
text(slide, "这里有个关键选择：每一步存「完整状态」，不是存「变化」",
     left=MARGIN, top=5.26, width=CONTENT_W, height=0.32, size=13, color=INK, bold=True)

card(slide, left=MARGIN, top=5.7, width=5.6, height=1.0)
text(slide, "存「变化」", left=MARGIN + 0.3, top=5.82, width=2.4, height=0.28,
     size=12, color=INK2, bold=True)
text(slide, "退到第 5 步：从第 1 步一路重放上来", left=MARGIN + 0.3, top=6.18,
     width=5.0, height=0.3, size=11, color=INK3)

card(slide, left=6.95, top=5.7, width=5.55, height=1.0, accent=ACCENT)
text(slide, "存「完整快照」 ← 我们选这个", left=7.25, top=5.82, width=4.6, height=0.28,
     size=12, color=ACCENT, bold=True)
text(slide, "退到第 5 步：直接取第 5 帧，瞬间的", left=7.25, top=6.18,
     width=4.9, height=0.3, size=11, color=INK3)
page_number(slide, 16, TOTAL)


# ── 17 怎么保证记下来的东西是对的 ──────────────────────
slide = new_slide()
label(slide, "怎么实现的 ④")
title(slide, "怎么保证记下来的东西是对的")

# 左：行号
card(slide, left=MARGIN, top=1.85, width=7.0, height=4.55, accent=DANGER)
text(slide, "行号", left=MARGIN + 0.4, top=2.0, width=2.0, height=0.34,
     size=16, color=INK, bold=True)

text(slide, "错误做法：在代码里写死「这步在第 7 行」", left=MARGIN + 0.4, top=2.45,
     width=6.2, height=0.3, size=12, color=DANGER, bold=True)
text(slide, "你在文件顶部加一行 import，原来的第 7 行就变成第 8 行，"
           "但标记还是 7——页面不会报错，只是永远高亮错行。",
     left=MARGIN + 0.4, top=2.8, width=6.2, height=0.6, size=11, color=INK3,
     line_spacing=1.45)

rule(slide, top=3.48, left=MARGIN + 0.4, width=6.2)

text(slide, "正确做法：不写死，执行时读", left=MARGIN + 0.4, top=3.6,
     width=6.2, height=0.3, size=12, color=SUCCESS, bold=True)
fixes = [
    "记录函数被调用时，直接读调用者的行号（sys._getframe）",
    "源码用 inspect.getsourcelines 取，就是正在跑的那段",
    "装饰器会让起始行偏移，用 ast 找真正的 def 行",
    "测试断言：每步的行号必须是记录函数那一行，且每行都要被执行到",
    "前端越界就不高亮，绝不按事件类型猜",
]
for index, item in enumerate(fixes):
    top = 3.98 + index * 0.44
    text(slide, f"·  {item}", left=MARGIN + 0.4, top=top, width=6.2, height=0.3,
         size=10.5, color=INK2)

# 右：状态
card(slide, left=8.2, top=1.85, width=4.3, height=4.55)
text(slide, "状态", left=8.55, top=2.0, width=2.0, height=0.34,
     size=16, color=INK, bold=True)

text(slide, "错误做法：存引用", left=8.55, top=2.45, width=3.7, height=0.28,
     size=12, color=DANGER, bold=True)
text(slide, "把当前数组的引用放进帧里。后面继续交换时改的是同一个数组，"
           "历史帧被一起改掉。",
     left=8.55, top=2.78, width=3.7, height=0.62, size=10.5, color=INK3, line_spacing=1.4)

rule(slide, top=3.5, left=8.55, width=3.6)

text(slide, "正确做法：每次新建", left=8.55, top=3.62, width=3.7, height=0.28,
     size=12, color=SUCCESS, bold=True)
text(slide, "每一帧都是新对象，互不影响。",
     left=8.55, top=3.95, width=3.7, height=0.3, size=10.5, color=INK3)

text(slide, "测试守这一条：所有帧的对象 id 必须互不相同。",
     left=8.55, top=4.45, width=3.7, height=0.62, size=10.5, color=INK2, line_spacing=1.4)

text(slide, "第 4 条真抓到过问题：加拓扑排序时，有一行代码写了但从没被执行，测试直接报红。",
     left=MARGIN, top=6.56, width=CONTENT_W, height=0.3, size=11.5, color=SUCCESS)
page_number(slide, 17, TOTAL)


# ── 18 技术栈 ───────────────────────────────────────────
slide = new_slide()
label(slide, "怎么实现的 ⑤")
title(slide, "前后端各用了什么")

groups = [
    ("后端 · Python", ACCENT, [
        ("Python 3.13", "类型标注 + dataclass，让非法状态写不出来"),
        ("FastAPI", "接口自带文档，参数校验内置"),
        ("Pydantic v2", "判别联合描述九种状态"),
        ("uvicorn", "ASGI 服务器，一条命令启动"),
    ]),
    ("前端 · React", SUCCESS, [
        ("React 19 + TS", "类型对不上就编译不过"),
        ("Vite", "构建 0.5 秒，开发热更新"),
        ("Tailwind v4", "设计 token 直接写进 CSS 变量"),
        ("react-router", "深链接：/algorithms/quick-sort?step=12"),
    ]),
]
for index, (head, color, items) in enumerate(groups):
    left = MARGIN + index * 6.0
    card(slide, left=left, top=1.95, width=5.65, height=3.35, accent=color)
    text(slide, head, left=left + 0.4, top=2.12, width=4.8, height=0.34,
         size=15, color=color, bold=True)
    for row, (name, why) in enumerate(items):
        top = 2.62 + row * 0.64
        text(slide, name, left=left + 0.4, top=top, width=1.9, height=0.3,
         size=11.5, color=INK, font=MONO, bold=True)
        text(slide, why, left=left + 2.35, top=top + 0.01, width=3.1, height=0.3,
         size=10.5, color=INK3)

text(slide, "工程与部署", left=MARGIN, top=5.68, width=4.0, height=0.32,
     size=13, color=INK3)
tools = [
    ("Playwright", "217 个端到端 + 148 项视觉审计"),
    ("oxlint", "0 warning"),
    ("Docker + Render", "一条命令部署到公网"),
]
for index, (name, why) in enumerate(tools):
    left = MARGIN + index * 3.95
    text(slide, name, left=left, top=6.1, width=2.4, height=0.3,
         size=12, color=ACCENT, font=MONO, bold=True)
    text(slide, why, left=left, top=6.42, width=3.4, height=0.3,
         size=10.5, color=INK3)
page_number(slide, 18, TOTAL)

# ── 19 收尾 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "总结")
title(slide, "做到了什么，还差什么")

text(slide, "已经能用", left=MARGIN, top=2.1, width=5.2, height=0.34,
     size=15, color=SUCCESS, bold=True)
for index, item in enumerate([
    "25 个算法 + 9 种可视化形态",
    "自定义代码区：在线练习刚学的算法",
    "11 个函数实验，5 个主题",
    "进程管理：概念 + 调度 + 死锁",
    "单步 / 回退 / 跳转 / 筛选 / 分享",
]):
    text(slide, f"— {item}", left=MARGIN, top=2.55 + index * 0.48, width=5.2, height=0.32,
         size=13, color=INK2)

text(slide, "还差什么", left=7.0, top=2.1, width=5.2, height=0.34,
     size=15, color=DANGER, bold=True)
for index, item in enumerate([
    "无法运行或可视化的代码（input、受限 import、引用图）",
    "面向对象方法主题（对象展示已就绪）",
    "线程并发、动态规划",
    "更严格的沙箱（容器隔离）",
]):
    text(slide, f"— {item}", left=7.0, top=2.55 + index * 0.48, width=5.4, height=0.32,
         size=13, color=INK2)

rule(slide, top=4.95, color=ACCENT)
text(slide, "它不是一个「演示动画」的集合，\n而是一个能停、能改、能验证的算法练习场。",
     left=MARGIN, top=5.15, width=CONTENT_W, height=0.95, size=19, color=INK, bold=True,
     line_spacing=1.6)
text(slide, "github.com/jiayin0123/algolens          algolens-8xzl.onrender.com",
     left=MARGIN, top=6.45, width=CONTENT_W, height=0.32, size=12, color=INK3, font=MONO)
page_number(slide, 19, TOTAL)


OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"saved: {OUT}  ({OUT.stat().st_size // 1024} KB)  slides={len(prs.slides)}")
