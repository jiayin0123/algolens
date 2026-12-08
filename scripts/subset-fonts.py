#!/usr/bin/env python
"""把 Noto Sans SC 子集化成只含页面实际用到的字符，产物通常只有几十 KB。

为什么放在构建期跑，而不是一次性生成：
    字体子集必须和文案同步。文案改了而子集没更新，新出现的字会回落到系统字体，
    肉眼能看到"标题里有一个字字形不一样"。所以每次 build 前重跑一遍。

用法：
    py -3 scripts/subset-fonts.py            # 生成子集
    py -3 scripts/subset-fonts.py --check    # 只检查，不写文件

设计原则：
    - 找不到源字体 / 缺 fonttools 时只告警、退出码 0 —— 不能因为字体让整个构建挂掉，
      此时沿用仓库里已提交的旧子集，前端仍可正常构建。
    - 子集字体只覆盖"构建时存在"的字符，这是刻意的取舍：换来 40KB 而不是 8MB。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Windows 控制台默认 GBK，打印缺字表格时会崩；统一转 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

# 需要扫描的文案来源：前端源码 + 后端算法文案（后端文案最终也会渲染到页面）
SCAN_DIRS = [FRONTEND / "src", ROOT / "backend" / "app"]
SCAN_FILES = [FRONTEND / "index.html"]
SCAN_SUFFIXES = {".tsx", ".ts", ".html", ".py", ".mdx"}

OUT_DIR = FRONTEND / "src" / "assets" / "fonts"
OUT_FILE = OUT_DIR / "noto-sans-sc-subset.woff2"

# 源字体候选：优先可变字体（一份文件覆盖 100–900 全部字重）
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
    ROOT / "fonts-src" / "NotoSansSC-VF.ttf",
    Path(r"C:\Windows\Fonts\NotoSansSC-Regular.otf"),
    ROOT / "fonts-src" / "NotoSansSC-Regular.otf",
]

# 基础字符集：ASCII + 中文标点 + 数学/箭头/上下标。
# 这些不依赖文案，必须常驻，否则数字、单位、复杂度符号会缺字。
BASE_CHARS = (
    "".join(chr(c) for c in range(0x20, 0x7F))
    + "　、。，．·；：？！“”‘’「」『』（）〔〕【】《》〈〉—…～×÷"
    + "±≤≥≈≠∞√∑∏∆π°′″‰→←↑↓↔⇒⇐⇔•●○■□▪▫◆◇★☆"
    + "ΘΩθωαβγδεζηλμπσφχψ"
    + "⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉"
)


def iter_source_files():
    for directory in SCAN_DIRS:
        if not directory.exists():
            continue
        for path in directory.rglob("*"):
            if path.is_file() and path.suffix in SCAN_SUFFIXES:
                yield path
    for path in SCAN_FILES:
        if path.exists():
            yield path


def collect_chars() -> tuple[set[str], int]:
    chars: set[str] = set(BASE_CHARS)
    count = 0
    for path in iter_source_files():
        try:
            chars.update(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError) as exc:  # 二进制或权限问题，跳过
            print(f"  ! 跳过 {path.name}: {exc}")
            continue
        count += 1
    # 只保留可打印字符，去掉换行/制表等
    chars = {c for c in chars if c.isprintable() or c in "\u3000"}
    return chars, count


def find_font() -> Path | None:
    for candidate in FONT_CANDIDATES:
        if candidate.exists():
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="子集化中文标题字体")
    parser.add_argument("--check", action="store_true", help="只检查覆盖度，不写文件")
    args = parser.parse_args()

    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        print("[fonts] 缺少 fonttools，跳过子集化（沿用已提交的子集字体）")
        print("        安装：py -3 -m pip install fonttools brotli")
        return 0

    chars, scanned = collect_chars()
    text = "".join(sorted(chars))

    source = find_font()
    if source is None:
        print("[fonts] 未找到 Noto Sans SC 源字体，跳过子集化（沿用已提交的子集字体）")
        print(f"        候选路径：{', '.join(str(p) for p in FONT_CANDIDATES)}")
        return 0

    print(f"[fonts] 扫描 {scanned} 个文件，收集 {len(chars)} 个字符")
    print(f"[fonts] 源字体 {source.name}（{source.stat().st_size / 1024 / 1024:.1f} MB）")

    font = TTFont(source, fontNumber=0) if source.suffix.lower() == ".ttc" else TTFont(source)

    axes = [a.axisTag for a in font["fvar"].axes] if "fvar" in font else []
    print(f"[fonts] 可变轴：{axes or '无（静态字体）'}")

    cmap = font.getBestCmap()
    missing = sorted(c for c in chars if ord(c) not in cmap)

    if args.check:
        print(f"[fonts] 缺字 {len(missing)} 个：{''.join(missing[:60]) or '无'}")
        return 0

    options = subset.Options()
    options.flavor = "woff2"
    # 只保留排版需要的特性；Noto 自带大量语言/竖排特性，全留会让子集体积翻倍
    options.layout_features = ["kern", "liga", "locl"]
    options.name_IDs = ["*"]
    options.name_languages = ["en"]
    options.name_legacy = True
    options.notdef_outline = True
    options.recalc_bounds = True
    options.prune_unicode_ranges = True
    options.hinting = False
    options.drop_tables += ["DSIG", "meta"]

    subsetter = subset.Subsetter(options=options)
    subsetter.populate(text=text)
    subsetter.subset(font)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    font.flavor = "woff2"
    font.save(OUT_FILE)

    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"[fonts] 输出 {OUT_FILE.relative_to(ROOT)}（{size_kb:.1f} KB）")
    if missing:
        print(f"[fonts] 源字体缺 {len(missing)} 个字符（将回落到系统字体）：{''.join(missing[:40])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
