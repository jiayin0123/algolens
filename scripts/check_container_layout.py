"""模拟容器运行时：dist 不在默认位置，靠 ALGOLENS_DIST 指过去。

用法：先把 frontend/dist 拷到 %TEMP%\\algolens-static，再跑本脚本。
"""

from __future__ import annotations

import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

tmp = Path(os.environ["TEMP"]) / "algolens-static"
if not (tmp / "index.html").exists():
    raise SystemExit(f"先准备好 {tmp}（从 frontend/dist 复制）")

os.environ["ALGOLENS_DIST"] = str(tmp)

from app.main import DIST, app  # noqa: E402

import uvicorn  # noqa: E402

print("DIST =", DIST)
print("index.html 存在 =", (DIST / "index.html").exists())

config = uvicorn.Config(app, host="127.0.0.1", port=8123, log_level="error")
server = uvicorn.Server(config)
threading.Thread(target=server.run, daemon=True).start()
time.sleep(4)


def probe(path: str) -> None:
    with urllib.request.urlopen(f"http://127.0.0.1:8123{path}", timeout=10) as response:
        body = response.read(4000).decode("utf-8", "replace")
        is_html = "<!doctype html" in body.lower()
        has_root = 'id="root"' in body
        print(f"{path:<28} HTTP {response.status}  html={is_html}  root={has_root}")


for route in ["/api/v1/health", "/algorithms/bubble-sort", "/no-such-route"]:
    probe(route)

server.should_exit = True
time.sleep(1)