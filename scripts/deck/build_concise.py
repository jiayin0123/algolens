"""生成 AlgoLens 精简版答辩 PPT（10 页）。

不覆盖原版：输出到 docs/AlgoLens-刘家印-2510110499-精简版.pptx。
结构：原因 → 真实界面与基础功能 → 使用方法 → 内在逻辑。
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
OUT = ROOT / "docs" / "AlgoLens-刘家印-2510110499-精简版.pptx"

CANVAS = RGBColor(0xFB, 0xFA, 0xF8)
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x19, 0x17)
INK2 = RGBColor(0x4F, 0x4C, 0x45)
INK3 = RGBColor(0x6F, 0x6A, 0x60)
ACCENT = RGBColor(0x5B, 0x5B, 0xD6)
BORDER = RGBColor(0xE6, 0xE2, 0xDA)

FONT = "Microsoft YaHei"
MONO = "Consolas"
MARGIN = 0.85
SLIDE_W = 13.333
SLIDE_H = 7.5
CONTENT_W = SLIDE_W - 2 * MARGIN
TOTAL = 10

prs = Presentation()
prs.slide_width = Inches(SLIDE_W)
prs.slide_height = Inches(SLIDE_H)
BLANK = prs.slide_layouts[6]


def new_slide():
    slide = prs.slides.add_slide(BLANK)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = CANVAS
    return slide


def text(slide, value, *, left, top, width, height, size=20, color=INK, bold=False,
         font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.3):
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
    text(slide, value, left=MARGIN, top=0.42, width=CONTENT_W, height=0.28,
         size=12, color=INK3)


def title(slide, value, *, size=29, height=0.72):
    text(slide, value, left=MARGIN, top=0.82, width=CONTENT_W, height=height,
         size=size, color=INK, bold=True, line_spacing=1.15)


def footer(slide, index):
    text(slide, "AlgoLens", left=MARGIN, top=7.08, width=1.2, height=0.2,
         size=10, color=INK3, font=MONO)
    text(slide, f"{index:02d} / {TOTAL:02d}", left=SLIDE_W - MARGIN - 0.9, top=7.08,
         width=0.9, height=0.2, size=10, color=INK3, font=MONO, align=PP_ALIGN.RIGHT)


def card(slide, *, left, top, width, height, accent=False):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                                 Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = SURFACE
    box.line.color.rgb = ACCENT if accent else BORDER
    box.line.width = Pt(0.8)
    box.shadow.inherit = False
    box.adjustments[0] = 0.05
    return box


def picture(slide, filename, *, left, top, width, height):
    path = ASSETS / filename
    with Image.open(path) as image:
        ratio = image.size[0] / image.size[1]
    box_ratio = width / height
    if ratio > box_ratio:
        draw_w, draw_h = width, width / ratio
    else:
        draw_h, draw_w = height, height * ratio
    x = left + (width - draw_w) / 2
    y = top + (height - draw_h) / 2
    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                                   Inches(draw_w), Inches(draw_h))
    frame.fill.background()
    frame.line.color.rgb = BORDER
    frame.line.width = Pt(0.75)
    frame.shadow.inherit = False
    frame.adjustments[0] = 0.02
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(draw_w), Inches(draw_h))
    return x, y, draw_w, draw_h


def feature(slide, head, body, *, left, top, width, height=0.8, size=20):
    text(slide, head, left=left, top=top, width=width, height=0.34,
         size=size, color=INK, bold=True)
    if body:
        text(slide, body, left=left, top=top + 0.43, width=width, height=height - 0.43,
             size=16, color=INK3, line_spacing=1.35)


# 01 封面
slide = new_slide()
text(slide, "PYTHON 课程设计", left=MARGIN, top=0.85, width=CONTENT_W, height=0.3,
     size=13, color=INK3)
text(slide, "AlgoLens", left=MARGIN, top=1.45, width=CONTENT_W, height=1.15,
     size=58, color=INK, bold=True, line_spacing=1.0)
text(slide, "把算法过程看清楚", left=MARGIN, top=2.7, width=CONTENT_W, height=0.62,
     size=34, color=ACCENT, bold=True)
text(slide, "真实界面 · 基础功能 · 使用方法 · 内在逻辑", left=MARGIN, top=3.55,
     width=CONTENT_W, height=0.42, size=20, color=INK2)
rule(slide, top=4.5)
stats = [("62", "算法条目"), ("59", "可执行算法"), ("11", "函数实验"), ("6", "进程演示")]
for index, (value, name) in enumerate(stats):
    left = MARGIN + index * 2.95
    text(slide, value, left=left, top=4.82, width=1.2, height=0.55,
         size=30, color=INK, bold=True, font=MONO)
    text(slide, name, left=left, top=5.42, width=2.1, height=0.3,
         size=16, color=INK3)
text(slide, "刘家印　·　2026 年 12 月", left=MARGIN, top=6.45, width=CONTENT_W,
     height=0.32, size=16, color=INK2)
footer(slide, 1)


# 02 原因与受众
slide = new_slide()
label(slide, "为什么做")
title(slide, "抽象的算法不直观，过一段时间就容易忘")
text(slide, "逻辑复杂，难以理解；\n过一阵，只剩结论。", left=MARGIN, top=1.9,
     width=6.0, height=1.45, size=27, color=INK, bold=True, line_spacing=1.45)
text(slide, "本产品旨在解决这个问题：\n展开算法过程，帮助深入理解各个算法的本质。",
     left=MARGIN, top=3.65, width=6.1, height=1.3, size=21, color=INK2, line_spacing=1.5)
card(slide, left=7.35, top=1.85, width=5.1, height=3.55, accent=True)
text(slide, "面向谁", left=7.75, top=2.15, width=4.2, height=0.38,
     size=20, color=ACCENT, bold=True)
for index, item in enumerate(["算法初学者", "算法爱好者", "面试求职者"]):
    text(slide, item, left=7.75, top=2.85 + index * 0.7, width=4.2, height=0.42,
         size=24, color=INK, bold=True)
rule(slide, top=5.75, color=ACCENT)
text(slide, "能停在每一步看，也能自己写一遍。", left=MARGIN, top=6.0,
     width=CONTENT_W, height=0.5, size=24, color=INK, bold=True)
footer(slide, 2)


# 03 真实界面
slide = new_slide()
label(slide, "真实界面")
title(slide, "代码、状态和解说，在同一帧里")
picture(slide, "detail-workarea.png", left=MARGIN, top=1.75, width=8.05, height=4.15)
features = [
    ("① 可视化舞台", "当前数据状态"),
    ("② 步骤解说", "这一步做了什么"),
    ("③ 代码高亮", "正在执行哪一行"),
    ("④ 播放控制", "停、退、拖动"),
]
for index, (head, body) in enumerate(features):
    feature(slide, head, body, left=9.25, top=1.85 + index * 1.05, width=3.15)
text(slide, "每一步都可停、可退、可重看。", left=MARGIN, top=6.3,
     width=CONTENT_W, height=0.4, size=21, color=INK, bold=True)
footer(slide, 3)


# 04 基础功能
slide = new_slide()
label(slide, "基础功能")
title(slide, "基础操作，都是让你停在想看的那一步")
picture(slide, "panel-playback.png", left=MARGIN, top=1.75, width=11.63, height=1.4)
items = [
    ("播放 / 单步", "空格、← →"),
    ("回退 / 跳转", "直接到第 i 帧"),
    ("事件筛选", "只看比较、交换"),
    ("Python / C++", "代码区一键切换"),
]
for index, (head, body) in enumerate(items):
    left = MARGIN + index * 2.97
    card(slide, left=left, top=3.45, width=2.7, height=1.35)
    text(slide, head, left=left + 0.23, top=3.72, width=2.25, height=0.38,
         size=20, color=INK, bold=True)
    text(slide, body, left=left + 0.23, top=4.22, width=2.25, height=0.32,
         size=16, color=INK3)
text(slide, "C++ 是参考实现；逐帧行号高亮属于 Python 执行。", left=MARGIN, top=5.45,
     width=CONTENT_W, height=0.4, size=17, color=INK2)
footer(slide, 4)


# 05 练习场
slide = new_slide()
label(slide, "真实界面 · 练习场")
title(slide, "从算法页带着题来，自己写一遍")
picture(slide, "practice-from.png", left=MARGIN, top=1.7, width=7.1, height=4.95)
feature(slide, "示例输入已填好", "打开就能运行", left=8.35, top=1.95, width=4.0)
feature(slide, "TODO 骨架", "不直接给答案", left=8.35, top=3.15, width=4.0)
feature(slide, "运行后逐帧回看", "看自己的变量怎么变", left=8.35, top=4.35, width=4.0)
text(slide, "也可以自由写 Python。", left=8.35, top=5.75, width=4.0, height=0.4,
     size=18, color=INK2)
footer(slide, 5)


# 06 两个实验室
slide = new_slide()
label(slide, "真实界面 · 两个实验室")
title(slide, "函数实验室看运行时，进程管理看系统")
picture(slide, "functions-from.png", left=MARGIN, top=1.7, width=5.65, height=3.95)
picture(slide, "scheduling-from.png", left=6.85, top=1.7, width=5.65, height=3.95)
text(slide, "函数实验室", left=MARGIN, top=5.85, width=5.5, height=0.38,
     size=22, color=INK, bold=True)
text(slide, "调用栈 · 作用域 · 对象引用", left=MARGIN, top=6.32, width=5.5, height=0.32,
     size=17, color=INK2)
text(slide, "进程管理", left=6.85, top=5.85, width=5.5, height=0.38,
     size=22, color=INK, bold=True)
text(slide, "调度 · 时间片 · 死锁", left=6.85, top=6.32, width=5.5, height=0.32,
     size=17, color=INK2)
footer(slide, 6)


# 07 怎么用：主流程
slide = new_slide()
label(slide, "怎么使用")
title(slide, "看一个算法，写一遍，再回来对照")
picture(slide, "home-learning.png", left=MARGIN, top=1.65, width=11.63, height=2.8)
flow = [("1", "选算法"), ("2", "看步骤"), ("3", "去练习场"), ("4", "回来对照")]
for index, (number, name) in enumerate(flow):
    left = MARGIN + index * 2.98
    card(slide, left=left, top=4.8, width=2.65, height=1.1, accent=index in (0, 2))
    text(slide, number, left=left + 0.22, top=5.02, width=0.35, height=0.35,
         size=18, color=ACCENT, font=MONO, bold=True)
    text(slide, name, left=left + 0.65, top=4.98, width=1.8, height=0.42,
         size=21, color=INK, bold=True)
text(slide, "主线：算法库 ⇄ 练习场", left=MARGIN, top=6.35, width=CONTENT_W,
     height=0.35, size=19, color=INK2)
footer(slide, 7)


# 08 怎么用：延伸与回链
slide = new_slide()
label(slide, "怎么使用 · 延伸")
title(slide, "相关入口带着来源，也能返回原算法")
picture(slide, "detail-next.png", left=MARGIN, top=1.75, width=8.1, height=2.9)
relations = ["递归 → 调用栈", "队列 → 时间片轮转", "活动选择 → 短作业优先"]
for index, item in enumerate(relations):
    text(slide, item, left=9.25, top=1.85 + index * 0.72, width=3.2, height=0.42,
         size=19, color=INK, bold=True)
rule(slide, top=5.05)
notes = ["入口带来源", "目标页有回链", "只显示真实关联"]
for index, item in enumerate(notes):
    left = MARGIN + index * 3.95
    text(slide, item, left=left, top=5.45, width=3.5, height=0.4,
         size=21, color=INK, bold=True)
text(slide, "函数实验室和进程管理是延伸，不是每个算法的必经步骤。", left=MARGIN, top=6.25,
     width=CONTENT_W, height=0.35, size=17, color=INK2)
footer(slide, 8)


# 09 内在逻辑
slide = new_slide()
label(slide, "内在逻辑")
title(slide, "真实执行，保存快照，再逐帧回放")
steps = [
    ("① Python 执行", "算法真的跑一遍"),
    ("② 保存 Step", "行号 + 状态 + 解说"),
    ("③ 前端回放", "第 i 帧画第 i 份"),
]
for index, (head, body) in enumerate(steps):
    left = MARGIN + index * 3.98
    card(slide, left=left, top=1.85, width=3.65, height=1.45, accent=index == 1)
    text(slide, head, left=left + 0.28, top=2.12, width=3.1, height=0.4,
         size=21, color=INK, bold=True)
    text(slide, body, left=left + 0.28, top=2.68, width=3.1, height=0.32,
         size=16, color=INK3)
card(slide, left=MARGIN, top=3.85, width=5.65, height=1.45)
text(slide, "算法库", left=MARGIN + 0.3, top=4.1, width=5.0, height=0.36,
     size=20, color=ACCENT, bold=True)
text(slide, "Tracer 在关键动作处记录", left=MARGIN + 0.3, top=4.62, width=5.0, height=0.34,
     size=18, color=INK2)
card(slide, left=6.85, top=3.85, width=5.65, height=1.45)
text(slide, "练习场", left=7.15, top=4.1, width=5.0, height=0.36,
     size=20, color=ACCENT, bold=True)
text(slide, "子进程执行，settrace 逐行记录", left=7.15, top=4.62, width=5.0, height=0.34,
     size=18, color=INK2)
rule(slide, top=5.8, color=ACCENT)
text(slide, "回退 = 读取第 i 帧，不重新执行。", left=MARGIN, top=6.05,
     width=CONTENT_W, height=0.45, size=24, color=INK, bold=True)
footer(slide, 9)


# 10 总结
slide = new_slide()
label(slide, "总结")
title(slide, "现在已经形成「看 → 练 → 延伸 → 回看」")
summary = [
    ("看", "62 个算法，分类检索，逐帧回放"),
    ("练", "示例输入 + TODO 骨架"),
    ("延伸", "函数实验室 + 进程管理"),
    ("对照", "Python / C++ 参考代码"),
]
for index, (head, body) in enumerate(summary):
    top = 1.85 + index * 0.78
    text(slide, head, left=MARGIN, top=top, width=1.15, height=0.38,
         size=21, color=ACCENT, bold=True)
    text(slide, body, left=MARGIN + 1.35, top=top, width=9.8, height=0.42,
         size=21, color=INK, bold=True)
rule(slide, top=5.15)
text(slide, "边界：C++ 不参与执行；练习场不是容器级沙箱；学习记录待做。",
     left=MARGIN, top=5.42, width=CONTENT_W, height=0.38, size=16, color=INK2)
text(slide, "github.com/jiayin0123/algolens", left=MARGIN, top=6.15,
     width=CONTENT_W, height=0.38, size=18, color=INK2, font=MONO)
footer(slide, 10)


OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"saved: {OUT}  ({OUT.stat().st_size // 1024} KB)  slides={len(prs.slides)}")
