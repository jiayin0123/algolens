"""把整页截图裁成适合幻灯片的比例。只保留首屏区域（信息最密的那一段）。"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "frontend" / "shots"
OUT = ROOT / "docs" / "deck-assets"

# (源文件, 输出名, 裁切高度)
CROPS = [
    ("home-light.png", "home.png", 2000),
    ("detail-light.png", "detail.png", 2000),
    ("functions-nested.png", "functions.png", 2400),
    ("scheduling-compare.png", "scheduling.png", 2400),
    ("deadlock-classic.png", "deadlock.png", 2400),
    ("analysis-perf.png", "analysis.png", 2200),
    ("demo-bubble-filter.png", "demoline.png", 2100),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for source, name, height in CROPS:
        path = SHOTS / source
        if not path.exists():
            print(f"跳过（不存在）：{source}")
            continue
        with Image.open(path) as image:
            width = image.size[0]
            crop_height = min(height, image.size[1])
            cropped = image.crop((0, 0, width, crop_height))
            # 统一压到 1600px 宽，控制文件体积
            if width > 1600:
                ratio = 1600 / width
                cropped = cropped.resize(
                    (1600, int(crop_height * ratio)), Image.LANCZOS
                )
            cropped = cropped.convert("RGB")
            target = OUT / name
            cropped.save(target, "JPEG", quality=88)
            print(f"{name}: {cropped.size}  {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()