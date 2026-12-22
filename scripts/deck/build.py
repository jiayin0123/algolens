"""生成 AlgoLens 答辩 PPT（学习闭环与使用体验版 · 15 页）。

主线：算法库 → 练习场；深挖：函数实验室 → 进程管理。
保留真实界面截图，删去红黑树案例页，重点讲清楚产品逻辑和用户体验。
"""

from __future__ import annotations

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

# ── 设计 token（沿用项目自己的暖纸白 + 冷强调）──────────────
CANVAS = RGBColor(0xFB, 0xFA, 0xF8)
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x19, 0x17)
INK2 = RGBColor(0x4F, 0x4C, 0x45)
INK3 = RGBColor(0x6F, 0x6A, 0x60)
ACCENT = RGBColor(0x5B, 0x5B, 0xD6)
SUCCESS = RGBColor(0x0F, 0x76, 0x6E)
WARM = RGBColor(0x9A, 0x5B, 0x1E)
DANGER = RGBColor(0x9F, 0x12, 0x39)
BORDER = RGBColor(0xE6, 0xE2, 0xDA)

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


def title(slide, value, *, size=30, height=1.0):
    text(slide, value, left=MARGIN, top=0.8, width=CONTENT_W, height=height,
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


def pill(slide, value, *, left, top, width, color=INK2, bg=SURFACE, size=11):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                                   Inches(width), Inches(0.3))
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(0.6)
    shape.shadow.inherit = False
    frame = shape.text_frame
    for attr in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(frame, attr, 0)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER
    run = paragraph.add_run()
    run.text = value
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.name = FONT
    return shape


def bullet(slide, value, *, left, top, width, height=0.55, size=15.5):
    text(slide, f"· {value}", left=left, top=top, width=width, height=height,
         size=size, color=INK2, line_spacing=1.35)


def bar_row(slide, name, value, *, top, max_value=13):
    text(slide, name, left=0.85, top=top - 0.015, width=1.75, height=0.28,
         size=12.5, color=INK2)
    track_left = 2.62
    track_width = 4.15
    track = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(track_left), Inches(top),
                                   Inches(track_width), Inches(0.16))
    track.fill.solid()
    track.fill.fore_color.rgb = BORDER
    track.line.fill.background()
    track.shadow.inherit = False
    track.adjustments[0] = 0.5

    fill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(track_left), Inches(top),
                                  Inches(track_width * value / max_value), Inches(0.16))
    fill.fill.solid()
    fill.fill.fore_color.rgb = ACCENT
    fill.line.fill.background()
    fill.shadow.inherit = False
    fill.adjustments[0] = 0.5

    text(slide, str(value), left=track_left + track_width + 0.18, top=top - 0.03,
         width=0.45, height=0.28, size=12.5, color=INK, font=MONO, bold=True)


TOTAL = 15

# ── 01 封面 ─────────────────────────────────────────────
slide = new_slide()
text(slide, "PYTHON 课程设计", left=MARGIN, top=1.15, width=CONTENT_W, height=0.32,
     size=13, color=INK3)
text(slide, "刘家印　·　2026 年 12 月", left=SLIDE_W - MARGIN - 3.5, top=1.15,
     width=3.5, height=0.32, size=13, color=INK3, align=PP_ALIGN.RIGHT)
text(slide, "AlgoLens", left=MARGIN, top=1.5, width=CONTENT_W, height=1.4,
     size=76, color=INK, bold=True, line_spacing=1.0)
text(slide, "把算法过程打开，让人看懂，也让人自己写", left=MARGIN, top=2.95, width=CONTENT_W,
     height=0.55, size=30, color=INK, bold=True)
text(slide, "从看懂一个算法，到亲手写出来，再拆开看运行时与系统", left=MARGIN,
     top=3.7, width=CONTENT_W, height=0.45, size=18, color=INK2)
rule(slide, top=4.75)
text(slide, "学：算法库　→　练：练习场　→　拆：函数实验室　→　看：进程管理", left=MARGIN,
     top=5.02, width=CONTENT_W, height=0.4, size=17, color=ACCENT, bold=True)
text(slide, "62 个算法条目　·　59 个可执行算法　·　11 个函数实验　·　6 个进程管理演示", left=MARGIN,
     top=5.62, width=CONTENT_W, height=0.35, size=14, color=INK3, font=MONO)
text(slide, "通常的学习顺序：算法库看过程 → 练习场写一遍 → 需要时再看函数实验室和进程管理。", left=MARGIN,
     top=6.2, width=CONTENT_W, height=0.35, size=14, color=INK2)
page_number(slide, 1, TOTAL)


# ── 02 问题 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "01 / 为什么做")
title(slide, "抽象的算法不直观，过一段时间就容易忘")
items = [
    ("不直观", "算法是抽象的。只读文字和公式，很难在脑子里看到它怎么运行。"),
    ("逻辑复杂", "循环、递归、指针和状态变化叠在一起，常常就卡在中间那一步。"),
    ("过一段时间就忘", "当时好像看懂了，过一阵只记得结论，中间过程还是说不出来。"),
]
for index, (head, body) in enumerate(items):
    left = MARGIN + index * 3.98
    card(slide, left=left, top=1.95, width=3.68, height=1.95, accent=ACCENT)
    text(slide, f"0{index + 1}", left=left + 0.3, top=2.18, width=0.6, height=0.32,
         size=14, color=ACCENT, font=MONO, bold=True)
    text(slide, head, left=left + 0.3, top=2.63, width=3.0, height=0.45,
         size=22, color=INK, bold=True)
    text(slide, body, left=left + 0.3, top=3.2, width=3.05, height=0.8,
         size=15, color=INK2, line_spacing=1.4)

rule(slide, top=4.18, color=ACCENT)
text(slide, "AlgoLens 想解决这个问题", left=MARGIN, top=4.38, width=CONTENT_W, height=0.34,
     size=15, color=ACCENT, bold=True)
text(slide, "把算法过程展开：能停在每一步看代码和状态，也能自己写一遍。\n"
           "目的很简单：帮助用户深入理解各个算法的本质，而不是只记住结论。",
     left=MARGIN, top=4.8, width=CONTENT_W, height=1.0, size=20, color=INK, line_spacing=1.5)
text(slide, "面向：算法初学者　·　算法爱好者　·　面试求职者",
     left=MARGIN, top=6.08, width=CONTENT_W, height=0.4, size=19, color=INK, bold=True)
text(slide, "可以先从算法库看起，再带着题去练习场；有余力再往下看函数和进程。",
     left=MARGIN, top=6.55, width=CONTENT_W, height=0.32, size=14, color=INK3)
page_number(slide, 2, TOTAL)


# ── 03 产品逻辑 ─────────────────────────────────────────
slide = new_slide()
label(slide, "02 / 产品逻辑")
title(slide, "四个入口：先学、再练，有余力再往下看")
cards = [
    ("学", "算法库", "看每一步状态\n代码行和解说同步", ACCENT, "输入：题目 / 示例"),
    ("练", "练习场", "自己写、自己跑\n从算法页带入骨架", ACCENT, "主闭环：学 → 练 → 回看"),
    ("拆", "函数实验室", "调用栈、作用域\n对象引用", SUCCESS, "延伸：运行时的内部"),
    ("看", "进程管理", "调度、时间片\n死锁演示", WARM, "延伸：多个程序一起跑"),
]
for index, (tag, head, body, color, footer) in enumerate(cards):
    left = MARGIN + index * 2.96
    card(slide, left=left, top=1.95, width=2.69, height=2.95, accent=color)
    text(slide, tag, left=left + 0.28, top=2.16, width=0.6, height=0.3,
         size=15, color=color, bold=True)
    text(slide, head, left=left + 0.28, top=2.53, width=2.1, height=0.38,
         size=21, color=INK, bold=True)
    text(slide, body, left=left + 0.28, top=3.1, width=2.1, height=0.82,
         size=14.5, color=INK2, line_spacing=1.4)
    text(slide, footer, left=left + 0.28, top=4.28, width=2.15, height=0.36,
         size=11.5, color=INK3)

text(slide, "前两个入口是最常用的路径：在算法库看懂，就去练习场自己写。",
     left=MARGIN, top=5.28, width=CONTENT_W, height=0.35, size=17, color=INK2)
text(slide, "函数实验室和进程管理是延伸，不是每个算法都需要。",
     left=MARGIN, top=5.68, width=CONTENT_W, height=0.35, size=17, color=INK2)
text(slide, "算法页下方会按内容推荐对应的延伸入口，目标页也会给出相关算法回链。", left=MARGIN,
     top=6.25, width=CONTENT_W, height=0.35, size=13.5, color=ACCENT)
page_number(slide, 3, TOTAL)


# ── 04 算法库 ───────────────────────────────────────────
slide = new_slide()
label(slide, "03 / 使用体验 · 算法库")
title(slide, "算法库：每一步都能看到对应的代码、状态和解说")
picture(slide, ASSETS / "detail-workarea.png", left=MARGIN, top=1.85, width=7.45,
        height=3.55, framed=True)
right = 8.55
bullet(slide, "每一步来自 Python 的真实执行，不是提前写好的动画。", left=right, top=1.9, width=3.95, height=0.6)
bullet(slide, "代码行、数据状态和解说，跟着同一个步骤一起更新。", left=right, top=2.72, width=3.95, height=0.6)
bullet(slide, "每一步都存了完整快照，回退和拖动都很快。", left=right, top=3.54, width=3.95, height=0.6)
bullet(slide, "点代码行可以跳过去；按事件筛选，只看交换等关键步骤。", left=right, top=4.36, width=3.95, height=0.6)
rule(slide, top=5.55, color=ACCENT)
text(slide, "先看明白它怎么动，再决定自己怎么写。", left=MARGIN, top=5.75, width=CONTENT_W,
     height=0.45, size=24, color=INK, bold=True)
text(slide, "62 个算法、10 个大类、29 个专题；播放、回退、点行跳转、事件筛选共用同一套交互。",
     left=MARGIN, top=6.25, width=CONTENT_W, height=0.32, size=13.5, color=INK3)
page_number(slide, 4, TOTAL)


# ── 05 分类 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "04 / 使用体验 · 找算法")
title(slide, "62 个算法，先按大类找，再按专题收窄")
picture(slide, ASSETS / "catalog-shortest-path.png", left=MARGIN, top=1.85, width=6.4,
        height=4.44, framed=True)
right = 7.55
text(slide, "10 个大类 · 29 个专题", left=right, top=1.85, width=4.9, height=0.38,
     size=22, color=INK, bold=True)
text(slide, "排序 8　查找 2　数组与技巧 3　数据结构 13\n图论 13　动态规划 10　字符串 3　回溯 5\n贪心 2　算法分析 3",
     left=right, top=2.4, width=4.9, height=1.25, size=15.5, color=INK2, line_spacing=1.55)
rule(slide, top=3.85, left=right, width=4.9)
text(slide, "图论细分", left=right, top=4.02, width=4.9, height=0.3, size=13, color=ACCENT, bold=True)
text(slide, "图遍历 · 最短路径 · 最小生成树\n连通性 · 网络流 · 二分图",
     left=right, top=4.4, width=4.9, height=0.85, size=16, color=INK2, line_spacing=1.5)
text(slide, "选「最短路径」后显示 4 个算法；卡片上带「图论 · 最短路径」标签。",
     left=right, top=5.6, width=4.9, height=0.7, size=14, color=INK3)
text(slide, "先选大类，再选专题。", left=MARGIN, top=6.55, width=CONTENT_W,
     height=0.3, size=13, color=INK2)
page_number(slide, 5, TOTAL)


# ── 06 下一步 ───────────────────────────────────────────
slide = new_slide()
label(slide, "05 / 使用体验 · 下一步")
title(slide, "算法页下面会给出下一步：先去练习场，再看相关延伸")
picture(slide, ASSETS / "detail-next.png", left=MARGIN, top=1.82, width=11.63,
        height=4.08, framed=True)
text(slide, "入口不是写死的：递归 → 调用栈　·　原地修改 → 对象引用　·　队列 → 时间片轮转　·　堆 → 优先级调度",
     left=MARGIN, top=6.05, width=CONTENT_W, height=0.32, size=13, color=INK2)
text(slide, "活动选择 → SJF　·　资源竞争 → 死锁　·　栈 → 函数调用栈",
     left=MARGIN, top=6.42, width=CONTENT_W, height=0.32, size=13, color=INK2)
page_number(slide, 6, TOTAL)


# ── 07 练习场 ───────────────────────────────────────────
slide = new_slide()
label(slide, "06 / 使用体验 · 练习场")
title(slide, "练习场会给一份 TODO 骨架，示例输入已经填好")
picture(slide, ASSETS / "practice-from.png", left=MARGIN, top=1.85, width=6.6,
        height=4.58, framed=True)
right = 7.75
bullet(slide, "从算法页过来，顶部会写「来自算法库：快速排序」。", left=right, top=1.9,
       width=4.7, height=0.8)
bullet(slide, "骨架只有示例输入、函数签名和 TODO，不提前给答案。", left=right, top=2.85,
       width=4.7, height=0.8)
bullet(slide, "自由写 Python 也还在：列表、矩阵、图、树都会自动变图。", left=right, top=3.8,
       width=4.7, height=0.8)
bullet(slide, "运行后可以逐帧回看；写完了可以回算法页对照。", left=right, top=4.75,
       width=4.7, height=0.8)
text(slide, "自由编写还在；更常用的是从算法页过来，自己写一遍。", left=MARGIN, top=6.55,
     width=CONTENT_W, height=0.3, size=13.5, color=ACCENT)
page_number(slide, 7, TOTAL)


# ── 08 操作体验 ─────────────────────────────────────────
slide = new_slide()
label(slide, "07 / 使用体验 · 操作")
title(slide, "播放、单步、筛选：都是为了停在想看的那一步")
picture(slide, ASSETS / "panel-playback.png", left=MARGIN, top=1.85, width=11.6,
        height=1.5, framed=True)
controls = [
    ("播放 / 暂停", "空格"),
    ("上一步 / 下一步", "← →"),
    ("跳到首尾", "Home / End"),
    ("拖到任意一步", "点进度条"),
    ("调速", "0.5× – 4×"),
]
for index, (name, key) in enumerate(controls):
    top = 3.8 + (index % 3) * 0.58
    left = MARGIN + (index // 3) * 5.8
    text(slide, name, left=left, top=top, width=2.3, height=0.32, size=15, color=INK2)
    text(slide, key, left=left + 2.5, top=top, width=2.5, height=0.32, size=13.5,
         color=INK3, font=MONO)
text(slide, "筛选：只看比较 / 交换 / 写入，把噪声关掉", left=MARGIN, top=5.65,
     width=CONTENT_W, height=0.35, size=15, color=INK2)
rule(slide, top=6.1, color=ACCENT)
text(slide, "回退不是重跑：每一帧是完整快照，回到第 i 帧不用重新执行。",
     left=MARGIN, top=6.28, width=CONTENT_W, height=0.35, size=16, color=INK, bold=True)
page_number(slide, 8, TOTAL)


# ── 09 C++ ─────────────────────────────────────────────
slide = new_slide()
label(slide, "08 / 使用体验 · 语言")
title(slide, "59 个算法都能切到 C++ 代码看")
picture(slide, ASSETS / "detail-cpp.png", left=MARGIN, top=1.85, width=4.0,
        height=3.9, framed=True)
right = 5.25
bullet(slide, "切换按钮就在代码面板标题栏：Python / C++。", left=right, top=1.9,
       width=7.2, height=0.5)
bullet(slide, "C++ 文件名变成 .cpp，带语法高亮；59 份都通过 g++ 语法检查。", left=right,
       top=2.55, width=7.2, height=0.55)
bullet(slide, "C++ 是静态参考，不参与当前 Python 逐帧执行；切回 Python 恢复行号高亮。",
       left=right, top=3.2, width=7.2, height=0.75)
bullet(slide, "语言选择会被记住，下个算法页面继续使用上次的选择。", left=right,
       top=4.1, width=7.2, height=0.5)
text(slide, "看懂 Python，也能对照 C++ 写法。", left=MARGIN, top=6.15, width=CONTENT_W,
     height=0.45, size=24, color=INK, bold=True)
text(slide, "C++ 是参考代码，不是第二条执行轨道。", left=MARGIN, top=6.62, width=CONTENT_W,
     height=0.32, size=13.5, color=INK3)
page_number(slide, 9, TOTAL)


# ── 10 函数实验室 ───────────────────────────────────────
slide = new_slide()
label(slide, "09 / 使用体验 · 函数实验室")
title(slide, "函数实验室：看函数调用、作用域和对象引用")
picture(slide, ASSETS / "functions-from.png", left=MARGIN, top=1.85, width=6.8,
        height=4.72, framed=True)
right = 7.95
bullet(slide, "11 个实验、5 个主题：调用、递归、作用域、引用、高阶函数。", left=right,
       top=1.9, width=4.5, height=0.8)
bullet(slide, "从算法页带着来源来，顶部显示「来自算法库」。", left=right, top=2.85,
       width=4.5, height=0.55)
bullet(slide, "底部列出相关算法回链：点一下回到原来的算法。", left=right, top=3.55,
       width=4.5, height=0.55)
bullet(slide, "递归 → 调用栈；原地修改 → 对象引用。", left=right, top=4.25,
       width=4.5, height=0.55)
text(slide, "算法里的递归，和函数实验室里的调用栈，是同一件事的两种视角。",
     left=MARGIN, top=6.55, width=CONTENT_W, height=0.3, size=13.5, color=ACCENT)
page_number(slide, 10, TOTAL)


# ── 11 进程管理 ─────────────────────────────────────────
slide = new_slide()
label(slide, "10 / 使用体验 · 进程管理")
title(slide, "进程管理：用调度和死锁再看一遍队列、堆、贪心")
picture(slide, ASSETS / "scheduling-from.png", left=MARGIN, top=1.85, width=6.8,
        height=4.72, framed=True)
right = 7.95
bullet(slide, "队列 → 时间片轮转：就绪队列取队首，用完时间片再放回。", left=right, top=1.9,
       width=4.5, height=0.8)
bullet(slide, "堆 → 优先级调度：每次取优先级最高的进程。", left=right, top=2.85,
       width=4.5, height=0.55)
bullet(slide, "活动选择 → 短作业优先 SJF：同一种贪心选择。", left=right, top=3.55,
       width=4.5, height=0.55)
bullet(slide, "Tarjan / 资源竞争 → 死锁：等待关系成环。", left=right, top=4.25,
       width=4.5, height=0.55)
bullet(slide, "页面同样显示来源，并给出相关算法回链。", left=right, top=4.95,
       width=4.5, height=0.55)
text(slide, "算法不是孤立的；换一个场景，它还能解释系统里的取舍。", left=MARGIN, top=6.55,
     width=CONTENT_W, height=0.3, size=13.5, color=ACCENT)
page_number(slide, 11, TOTAL)


# ── 12 首页学习路径 ─────────────────────────────────────
slide = new_slide()
label(slide, "11 / 使用体验 · 首页")
title(slide, "首页把学习路径摆出来，打开就能知道先做什么")
picture(slide, ASSETS / "home-learning.png", left=MARGIN, top=1.85, width=11.63,
        height=2.8, framed=True)
path_cards = [
    ("主闭环", "算法库 ⇄ 练习场", "学完就写，写完回看"),
    ("深挖 1", "函数实验室", "拆开看调用栈、作用域、引用"),
    ("深挖 2", "进程管理", "看调度、时间片、死锁"),
]
for index, (head, body, note) in enumerate(path_cards):
    left = MARGIN + index * 3.98
    card(slide, left=left, top=5.0, width=3.68, height=1.15, accent=ACCENT if index == 0 else SUCCESS)
    text(slide, head, left=left + 0.26, top=5.16, width=3.0, height=0.3,
         size=12, color=ACCENT if index == 0 else SUCCESS, bold=True)
    text(slide, body, left=left + 0.26, top=5.5, width=3.0, height=0.3,
         size=16, color=INK, bold=True)
    text(slide, note, left=left + 0.26, top=5.82, width=3.1, height=0.25,
         size=11.5, color=INK3)
text(slide, "这条路径已经上线在首页。", left=MARGIN, top=6.58,
     width=CONTENT_W, height=0.3, size=13.5, color=INK3)
page_number(slide, 12, TOTAL)


# ── 13 内容规模 ─────────────────────────────────────────
slide = new_slide()
label(slide, "12 / 内容规模")
title(slide, "现在的内容：62 个算法，29 个专题，59 份 C++ 参考")
stat_cards = [("62", "算法条目"), ("59", "可执行算法"), ("29", "二级专题"), ("59", "C++ 参考")]
for index, (value, name) in enumerate(stat_cards):
    left = MARGIN + index * 2.96
    card(slide, left=left, top=1.82, width=2.69, height=1.18)
    text(slide, value, left=left + 0.25, top=1.98, width=1.5, height=0.55,
         size=32, color=ACCENT, bold=True, font=MONO)
    text(slide, name, left=left + 0.25, top=2.55, width=2.1, height=0.3,
         size=12.5, color=INK3)

text(slide, "分类覆盖", left=MARGIN, top=3.34, width=3.0, height=0.3,
     size=13, color=INK3)
counts = [
    ("排序", 8), ("查找", 2), ("数组与技巧", 3), ("数据结构", 13), ("图论", 13),
    ("动态规划", 10), ("字符串", 3), ("回溯", 5), ("贪心", 2), ("算法分析", 3),
]
for index, (name, value) in enumerate(counts):
    bar_row(slide, name, value, top=3.74 + index * 0.285)

text(slide, "最近补进来", left=7.55, top=3.34, width=4.9, height=0.3,
     size=13, color=INK3)
text(slide, "12 个 LeetCode 高频算法", left=7.55, top=3.72, width=4.9, height=0.35,
     size=19, color=INK, bold=True)
text(slide, "二分图最大匹配 · 岛屿数量\n滑动窗口最大值 · 无重复字符最长子串\n子集 · 括号生成 · LRU 缓存",
     left=7.55, top=4.15, width=4.9, height=1.05, size=14, color=INK2, line_spacing=1.5)
text(slide, "图论细分", left=7.55, top=5.4, width=4.9, height=0.3,
     size=13, color=INK3)
text(slide, "图遍历 · 最短路径 · 最小生成树\n连通性 · 网络流 · 二分图",
     left=7.55, top=5.78, width=4.9, height=0.75, size=14, color=INK2, line_spacing=1.45)
text(slide, "pytest 4846　·　e2e 245　·　audit 296　·　tsc / oxlint 0", left=MARGIN, top=6.78,
     width=CONTENT_W, height=0.3, size=11.5, color=INK3, font=MONO)
page_number(slide, 13, TOTAL)


# ── 14 边界 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "13 / 边界")
title(slide, "现在还没做好的地方")
boundaries = [
    ("C++ 是参考代码", "59 份 C++ 静态展示，不参与逐帧执行；切到 C++ 时关闭 Python 行号高亮。"),
    ("练习场不是容器级沙箱", "子进程、超时、内存上限、导入白名单和限流；不能防刻意逃逸。"),
    ("输入规模有上限", "排序、DP、图论和回溯都限制输入规模，保证步骤数和可读性。"),
    ("学习记录还没做", "有学习闭环入口，但还没有账号、错题本和掌握度记录。"),
]
for index, (head, body) in enumerate(boundaries):
    left = MARGIN + (index % 2) * 5.96
    top = 1.88 + (index // 2) * 1.82
    card(slide, left=left, top=top, width=5.67, height=1.55, accent=DANGER)
    text(slide, head, left=left + 0.3, top=top + 0.2, width=4.9, height=0.35,
         size=18, color=INK, bold=True)
    text(slide, body, left=left + 0.3, top=top + 0.66, width=4.95, height=0.65,
         size=13.5, color=INK2, line_spacing=1.35)
rule(slide, top=5.65, color=ACCENT)
text(slide, "这些边界不妨碍它成为可用的学习工具；下一步才是判题、学习记录和更多内容。",
     left=MARGIN, top=5.83, width=CONTENT_W, height=0.35, size=15, color=INK2)
page_number(slide, 14, TOTAL)


# ── 15 结论 ─────────────────────────────────────────────
slide = new_slide()
label(slide, "结论")
title(slide, "把「看懂」变成「写得出」")
summary = [
    "学：算法库用逐帧回放、分类和 Python / C++ 对照把过程讲清楚。",
    "练：练习场带示例输入和 TODO 骨架，让用户自己写、自己跑。",
    "拆：函数实验室把调用栈、作用域和对象引用拆开。",
    "看：进程管理把队列、堆、贪心和死锁放进系统场景。",
]
for index, item in enumerate(summary):
    text(slide, f"0{index + 1}", left=MARGIN, top=1.95 + index * 0.78, width=0.5,
         height=0.32, size=14, color=ACCENT, font=MONO, bold=True)
    text(slide, item, left=MARGIN + 0.62, top=1.9 + index * 0.78, width=7.3,
         height=0.72, size=17, color=INK2, line_spacing=1.35)

card(slide, left=8.55, top=1.95, width=3.95, height=3.2, accent=ACCENT)
text(slide, "下一步入口有上下文", left=8.85, top=2.2, width=3.3, height=0.35,
     size=19, color=INK, bold=True)
text(slide, "算法页\n↓\n练习场 / 函数实验室 / 进程管理\n↓\n相关算法回链",
     left=8.85, top=2.65, width=3.2, height=2.25, size=15.5, color=ACCENT, bold=True,
     align=PP_ALIGN.CENTER, line_spacing=1.35)

rule(slide, top=5.35, color=ACCENT)
text(slide, "github.com/jiayin0123/algolens", left=MARGIN, top=5.62, width=6.0,
     height=0.32, size=14, color=INK2, font=MONO)
text(slide, "algolens-8xzl.onrender.com", left=7.2, top=5.62, width=5.2,
     height=0.32, size=14, color=INK2, font=MONO, align=PP_ALIGN.RIGHT)
text(slide, "从「看一遍」到「写一遍」，再到「讲得清」。", left=MARGIN, top=6.15,
     width=CONTENT_W, height=0.4, size=19, color=INK, bold=True)
page_number(slide, 15, TOTAL)


OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"saved: {OUT}  ({OUT.stat().st_size // 1024} KB)  slides={len(prs.slides)}")
