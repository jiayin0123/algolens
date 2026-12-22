"""以桌面上的 19 页原始答辩 PPT 为底稿生成 17 页修改版。

修改：替换第 2 页；新增算法库首页和使用逻辑；代码面板加入 Python/C++；
删除红黑树页；原 15–18 页合并为一页；同步算法数量与练习场名称。
原文件不覆盖。
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(r"C:\Users\jiayin\Desktop\AlgoLens-刘家印-2510110499(5).pptx")
ASSETS = ROOT / "docs" / "deck-assets"
OUT = ROOT / "docs" / "AlgoLens-刘家印-2510110499-桌面修改版.pptx"
DESKTOP_OUT = Path(r"C:\Users\jiayin\Desktop\AlgoLens-刘家印-2510110499(5)-修改版.pptx")

CANVAS = RGBColor(0xFB, 0xFA, 0xF8)
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x19, 0x17)
INK2 = RGBColor(0x4F, 0x4C, 0x45)
INK3 = RGBColor(0x6F, 0x6A, 0x60)
ACCENT = RGBColor(0x5B, 0x5B, 0xD6)
SUCCESS = RGBColor(0x0F, 0x76, 0x6E)
DANGER = RGBColor(0x9F, 0x12, 0x39)
BORDER = RGBColor(0xE6, 0xE2, 0xDA)
FONT = "Microsoft YaHei"
MONO = "Consolas"
MARGIN = 0.85
SLIDE_W = 13.333
SLIDE_H = 7.5
CONTENT_W = SLIDE_W - 2 * MARGIN

prs = Presentation(SOURCE)
BLANK = prs.slide_layouts[6]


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


def set_shape_text(shape, value):
    """替换文本但保留原框位置、字号、颜色、粗体与段落格式。"""
    frame = shape.text_frame
    old_paragraph = frame.paragraphs[0]
    old_run = old_paragraph.runs[0] if old_paragraph.runs else None
    size = old_run.font.size if old_run else Pt(14)
    bold = old_run.font.bold if old_run else False
    italic = old_run.font.italic if old_run else False
    name = old_run.font.name if old_run else FONT
    color = None
    if old_run is not None:
        try:
            color = old_run.font.color.rgb
        except (AttributeError, TypeError):
            color = None
    alignment = old_paragraph.alignment
    spacing = old_paragraph.line_spacing
    anchor = frame.vertical_anchor
    frame.clear()
    frame.vertical_anchor = anchor
    frame.word_wrap = True
    for index, line in enumerate(str(value).split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = alignment
        paragraph.line_spacing = spacing
        run = paragraph.add_run()
        run.text = line
        run.font.size = size
        run.font.bold = bold
        run.font.italic = italic
        run.font.name = name
        if color is not None:
            run.font.color.rgb = color


def replace_exact(slide, old, new):
    for shape in slide.shapes:
        if shape.has_text_frame and shape.text == old:
            set_shape_text(shape, new)
            return
    raise ValueError(f"未找到待替换文本：{old[:60]!r}")


def replace_everywhere(old, new):
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    if old in run.text:
                        run.text = run.text.replace(old, new)


def find_slide(fragment):
    for index, slide in enumerate(prs.slides):
        for shape in slide.shapes:
            if shape.has_text_frame and fragment in shape.text:
                return index, slide
    raise ValueError(f"未找到页面：{fragment}")


def clear_slide(slide):
    for shape in list(slide.shapes):
        slide.shapes._spTree.remove(shape._element)


def delete_slide(index):
    slide_id = prs.slides._sldIdLst[index]
    prs.part.drop_rel(slide_id.rId)
    del prs.slides._sldIdLst[index]


def insert_slide(index):
    slide = prs.slides.add_slide(BLANK)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = CANVAS
    slide_id = prs.slides._sldIdLst[-1]
    prs.slides._sldIdLst.remove(slide_id)
    prs.slides._sldIdLst.insert(index, slide_id)
    return slide


def rule(slide, *, top, left=MARGIN, width=CONTENT_W, color=BORDER):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top),
                                  Inches(width), Emu(9525))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    line.shadow.inherit = False
    return line


def label(slide, value):
    text(slide, value, left=MARGIN, top=0.46, width=CONTENT_W, height=0.28,
         size=12, color=INK3)


def title(slide, value, *, size=32):
    text(slide, value, left=MARGIN, top=0.8, width=CONTENT_W, height=0.9,
         size=size, color=INK, bold=True, line_spacing=1.2)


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


def picture(slide, filename, *, left, top, width, height, framed=True):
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
    if framed:
        frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                                       Inches(draw_w), Inches(draw_h))
        frame.fill.background()
        frame.line.color.rgb = BORDER
        frame.line.width = Pt(0.75)
        frame.shadow.inherit = False
        frame.adjustments[0] = 0.02
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(draw_w), Inches(draw_h))


def feature(slide, head, body, *, left, top, width):
    text(slide, head, left=left, top=top, width=width, height=0.36,
         size=18, color=INK, bold=True)
    text(slide, body, left=left, top=top + 0.45, width=width, height=0.55,
         size=13, color=INK3, line_spacing=1.4)


# 1) 封面、结构页、实用性、总结页同步数量与名称
_, cover = find_slide("让算法的执行过程可以")
replace_exact(
    cover,
    "算法库把每一步看清楚，自定义代码区让你写自己的代码、当场回放。\n从「看懂」到「写出来」——这是一个能停、能改、能验证的算法练习场。",
    "算法库把每一步看清楚，练习场让你写自己的代码、当场回放。\n主线是「算法库 ⇄ 练习场」；函数实验室和进程管理是延伸。",
)
replace_exact(
    cover,
    "26 个算法  ·  11 个函数实验  ·  4 种调度  ·  1 个自定义代码区",
    "62 个算法条目  ·  59 个可执行算法  ·  11 个函数实验  ·  6 个进程管理演示",
)

_, structure = find_slide("四个入口，一条主线")
replace_exact(structure, "四个入口，一条主线", "四个入口，先学再练")
replace_exact(structure, "26 个", "62 个")
replace_exact(structure, "排序 8 · 查找 2", "10 个大类 · 29 个专题")
replace_exact(structure, "数据结构 6 · 图论 7", "数据结构 13 · 图论 13")
replace_exact(structure, "分析 3", "DP 10 · 回溯 5")
replace_exact(structure, "写自己的 Python", "从算法页带题过来")
replace_exact(structure, "→ 写代码：逐帧回放", "→ 主线：学完就练")
replace_exact(structure, "→ 详情页：看调用栈", "→ 延伸：看调用栈")
replace_exact(structure, "→ 详情页：调度 / 死锁", "→ 延伸：调度 / 死锁")

_, abilities = find_slide("你能在这里做什么")
replace_exact(
    abilities,
    "26 个算法任选；也能在自定义代码区写自己的 Python，自动变图。",
    "62 个条目；59 个可执行算法可回放，也能去练习场自己写。",
)

_, summary = find_slide("已经做到什么，边界在哪")
replace_exact(summary, "— 26 个算法，代码 / 状态 / 讲解同步", "— 62 个条目，59 个可执行算法")
replace_exact(summary, "— 红黑树：变色、旋转、删除修复逐帧回放", "— 10 个大类、29 个专题")
replace_exact(summary, "— 自定义代码区：写 Python，自动变图并回放", "— 练习场：示例输入 + TODO 骨架")
replace_exact(summary, "— 函数实验室 11 个实验 + 进程管理 6 个演示", "— 59 个算法有 C++ 参考实现")
replace_exact(summary, "— 单步 / 回退 / 跳转 / 筛选 / 分享", "— 函数实验 11 个 + 进程管理演示 6 个")
replace_exact(summary, "不能跑任意代码", "C++ 是静态参考")
replace_exact(
    summary,
    "不支持 input()；os / sys / socket 等 import 被拦；死循环和超时会中止",
    "C++ 不参与逐帧执行；行号高亮与点行跳转在 Python 下使用",
)
replace_exact(summary, "只能画部分结构", "练习场不是容器级沙箱")
replace_exact(
    summary,
    "普通对象只显示属性表，不画引用图；动态规划暂无专用页面",
    "子进程隔离；不支持 input()，不能防刻意逃逸",
)
replace_exact(summary, "隔离不是容器级", "学习记录还没做")
replace_exact(
    summary,
    "子进程 + 超时 + 内存上限 + 白名单 + 限流；不能防刻意逃逸",
    "还没有账号、错题本和掌握度记录",
)

# 2) 第 2 页替换为刚确认的原因、受众与目标
_, second = find_slide("看懂结果，不等于看懂过程")
clear_slide(second)
label(second, "为什么做")
title(second, "抽象的算法不直观，过一段时间就容易忘", size=30)
text(second, "逻辑复杂，难以理解；\n过一阵，只剩结论。", left=MARGIN, top=1.9,
     width=6.0, height=1.45, size=27, color=INK, bold=True, line_spacing=1.45)
text(second, "展开算法过程，\n帮助深入理解各个算法的本质。", left=MARGIN, top=3.65,
     width=6.1, height=1.3, size=21, color=INK2, line_spacing=1.5)
card(second, left=7.35, top=1.85, width=5.1, height=3.55, accent=ACCENT)
text(second, "面向谁", left=7.75, top=2.15, width=4.2, height=0.38,
     size=20, color=ACCENT, bold=True)
for index, item in enumerate(["算法初学者", "算法爱好者", "面试求职者"]):
    text(second, item, left=7.75, top=2.85 + index * 0.7, width=4.2, height=0.42,
         size=24, color=INK, bold=True)
rule(second, top=5.75, color=ACCENT)
text(second, "能停在每一步看，也能自己写一遍。", left=MARGIN, top=6.0,
     width=CONTENT_W, height=0.5, size=24, color=INK, bold=True)

# 3) 代码面板页加入 Python / C++ 切换
_, code_slide = find_slide("代码亮标：知道现在跑到哪一行")
replace_exact(code_slide, "代码亮标：知道现在跑到哪一行", "代码面板：行号高亮，也能切换 Python / C++")
replace_exact(
    code_slide,
    "左边这一栏就是代码面板。执行的每一刻，当前行都会被高亮，左边还有一条色条，随时知道「跑到哪了」。",
    "Python 执行时，当前行会高亮；右上角可以切到 C++ 参考实现。",
)
replace_exact(code_slide, "单步、播放、拖动，高亮行都跟着变，不会晚一拍。", "Python 单步、播放、拖动，高亮行都跟着变。")
replace_exact(code_slide, "点任意一行，直接跳到这一行第一次被执行的那一步。", "Python 下点一行，跳到它首次执行的那一步。")
replace_exact(code_slide, "行号不会错", "Python / C++")
replace_exact(code_slide, "行号由程序执行时自动读出来，不是手写的常量。", "59 个算法都有 C++ 参考；C++ 不参与逐帧执行。")
replace_exact(code_slide, "演示：点代码第 10 行 → 画面直接跳到「交换」那一步", "切到 C++ 看参考；切回 Python 恢复行号高亮和点行跳转")
for shape in list(code_slide.shapes):
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        left, top, width, height = shape.left, shape.top, shape.width, shape.height
        code_slide.shapes._spTree.remove(shape._element)
        code_slide.shapes.add_picture(str(ASSETS / "detail-cpp.png"), left, top, width, height)
        break

# 4) 删除红黑树页
index, _ = find_slide("红黑树：复杂算法也能逐帧拆开")
delete_slide(index)

# 5) 原 15–18 页：保留第 15 页并重做，删除其余三页
for fragment in [
    "自定义代码区：用户代码怎么逐帧跑起来",
    "后端是怎么记下每一步的",
    "前后端各用了什么",
]:
    index, _ = find_slide(fragment)
    delete_slide(index)

_, principle = find_slide("数据是怎么流过来的")
clear_slide(principle)
label(principle, "怎么实现的")
title(principle, "真实执行，保存快照，再统一回放")
steps = [
    ("① Python 执行", "算法真的跑一遍"),
    ("② 保存 Step", "行号 + 状态 + 解说"),
    ("③ 前端回放", "第 i 帧画第 i 份"),
]
for index, (head, body) in enumerate(steps):
    left = MARGIN + index * 3.98
    card(principle, left=left, top=1.85, width=3.65, height=1.35, accent=ACCENT if index == 1 else None)
    text(principle, head, left=left + 0.28, top=2.1, width=3.1, height=0.36,
         size=19, color=INK, bold=True)
    text(principle, body, left=left + 0.28, top=2.62, width=3.1, height=0.3,
         size=13, color=INK3)
blocks = [
    ("算法库", "Tracer 读行号、复制状态、追加 Step"),
    ("练习场", "子进程 + settrace，逐行记录并推断成图"),
    ("技术栈", "FastAPI / Pydantic + React / TS / Vite"),
]
for index, (head, body) in enumerate(blocks):
    left = MARGIN + index * 3.98
    card(principle, left=left, top=3.65, width=3.65, height=1.5)
    text(principle, head, left=left + 0.28, top=3.88, width=3.1, height=0.34,
         size=16, color=ACCENT, bold=True)
    text(principle, body, left=left + 0.28, top=4.35, width=3.05, height=0.58,
         size=12, color=INK2, line_spacing=1.4)
rule(principle, top=5.65, color=ACCENT)
text(principle, "完整快照：回退就是读取第 i 帧，不重新执行。", left=MARGIN, top=5.95,
     width=CONTENT_W, height=0.45, size=23, color=INK, bold=True)

# 6) 网站结构后新增算法库首页
index, _ = find_slide("四个入口，先学再练")
catalog = insert_slide(index + 1)
label(catalog, "算法库 · 首页")
title(catalog, "先按分类找到要学的算法")
picture(catalog, "catalog-home.png", left=MARGIN, top=1.65, width=7.3, height=5.07)
feature(catalog, "62 个条目", "59 个可执行算法", left=8.55, top=1.9, width=3.85)
feature(catalog, "10 个大类 · 29 个专题", "先选大类，再选专题", left=8.55, top=3.15, width=3.85)
feature(catalog, "搜索 + 筛选", "图论可继续点最短路径", left=8.55, top=4.4, width=3.85)
text(catalog, "算法库刚进入时的真实页面", left=8.55, top=5.85, width=3.85, height=0.35,
     size=13, color=INK3)

# 7) 原理页前新增使用逻辑
index, _ = find_slide("真实执行，保存快照，再统一回放")
usage = insert_slide(index)
label(usage, "使用逻辑")
title(usage, "先看，再练，需要时继续往下看")
picture(usage, "home-learning.png", left=MARGIN, top=1.75, width=11.63, height=2.8)
flow = [
    ("学", "算法库"),
    ("练", "练习场"),
    ("拆", "函数实验室"),
    ("看", "进程管理"),
]
for index, (tag, head) in enumerate(flow):
    left = MARGIN + index * 2.98
    card(usage, left=left, top=4.85, width=2.65, height=1.15, accent=ACCENT if index < 2 else None)
    text(usage, tag, left=left + 0.25, top=5.05, width=0.45, height=0.35,
         size=17, color=ACCENT, bold=True)
    text(usage, head, left=left + 0.78, top=5.02, width=1.65, height=0.38,
         size=18, color=INK, bold=True)
text(usage, "主线：算法库 ⇄ 练习场；延伸入口按算法关联出现，目标页可返回。",
     left=MARGIN, top=6.35, width=CONTENT_W, height=0.35, size=15, color=INK2)

# 8) 全部旧称统一为练习场，并重排页码
replace_everywhere("自定义代码区", "练习场")

for index, slide in enumerate(prs.slides, 1):
    found = False
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        value = shape.text.strip()
        if len(value) == 2 and value.isdigit() and shape.top / 914400 > 6.7:
            set_shape_text(shape, f"{index:02d}")
            found = True
    if not found:
        text(slide, f"{index:02d}", left=SLIDE_W - MARGIN - 0.6, top=SLIDE_H - 0.56,
             width=0.6, height=0.3, size=11, color=INK3, font=MONO, align=PP_ALIGN.RIGHT)

assert len(prs.slides) == 17, len(prs.slides)
OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
shutil.copy2(OUT, DESKTOP_OUT)
print(f"saved: {OUT} ({OUT.stat().st_size // 1024} KB), slides={len(prs.slides)}")
print(f"desktop: {DESKTOP_OUT}")
