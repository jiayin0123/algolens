"""程序化校验 PPT：形状是否越界、文本是否可能溢出文本框。

python-pptx 无法测量真实排版，所以这里用保守估算：
中文字符按 1em 宽、拉丁按 0.55em 宽，行高按 1.45em。
估算值只用来发现"明显装不下"的框，不作为精确结论。
"""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "docs" / "AlgoLens-刘家印-2510110499.pptx"

EMU_PER_INCH = 914400


def char_width(ch: str) -> float:
    # 中日韩与全角标点按 1em，拉丁按 0.55em
    return 1.0 if ord(ch) > 0x2E80 else 0.55


def main() -> int:
    prs = Presentation(DECK)
    width = prs.slide_width / EMU_PER_INCH
    height = prs.slide_height / EMU_PER_INCH

    print(f"幻灯片 {len(prs.slides)} 页，尺寸 {width:.2f} × {height:.2f} 英寸")

    problems: list[str] = []

    for index, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if shape.left is None:
                continue
            left = shape.left / EMU_PER_INCH
            top = shape.top / EMU_PER_INCH
            right = left + shape.width / EMU_PER_INCH
            bottom = top + shape.height / EMU_PER_INCH

            # 1) 越界
            if left < -0.02 or top < -0.02 or right > width + 0.02 or bottom > height + 0.02:
                problems.append(
                    f"[第 {index} 页] 形状越界：{shape.shape_type} "
                    f"({left:.2f},{top:.2f})-({right:.2f},{bottom:.2f})"
                )

            if not shape.has_text_frame:
                continue

            frame = shape.text_frame
            value = frame.text
            if not value.strip():
                continue

            # 2) 估算需要的高度
            box_w = shape.width / EMU_PER_INCH
            needed_lines = 0
            max_size = 0.0
            for paragraph in frame.paragraphs:
                text_value = "".join(run.text for run in paragraph.runs)
                if not text_value:
                    continue
                size = max(
                    (run.font.size.pt for run in paragraph.runs if run.font.size),
                    default=14,
                )
                max_size = max(max_size, size)
                text_width_pt = sum(char_width(ch) for ch in text_value) * size
                line_width_pt = box_w * 72
                needed_lines += max(1, int(text_width_pt / max(line_width_pt, 1)) + 1)

            line_height = max_size * 1.45
            needed_h = (needed_lines * line_height) / 72
            box_h = shape.height / EMU_PER_INCH

            if needed_h > box_h * 1.2 and needed_h - box_h > 0.12:
                problems.append(
                    f"[第 {index} 页] 文本可能溢出：{value[:24]!r} "
                    f"需要≈{needed_h:.2f}in / 框高 {box_h:.2f}in"
                )

    if problems:
        print(f"\n发现 {len(problems)} 处需要留意：")
        for item in problems:
            print(" ", item)
    else:
        print("\n未发现越界或明显溢出")

    # 每页标题速览，确认叙事顺序
    print("\n标题序列：")
    for index, slide in enumerate(prs.slides, start=1):
        texts = [
            shape.text_frame.text.strip()
            for shape in slide.shapes
            if shape.has_text_frame and shape.text_frame.text.strip()
        ]
        head = texts[1] if len(texts) > 1 else (texts[0] if texts else "")
        print(f"  {index:02d}  {head[:46]}")

    return 0


if __name__ == "__main__":
    sys.exit(main())