"""`python -m app` 启动入口。

如果 frontend/dist 已经构建过，这个进程会同时提供 API 和页面——
评审只需要一条命令，不用装 Node、也不用起第二个服务。

固定 127.0.0.1:8000，与 frontend/vite.config.ts 的代理目标保持一致。
"""

from __future__ import annotations

import os
from pathlib import Path

import uvicorn


def main() -> None:
    host = os.getenv("ALGOLENS_HOST", "127.0.0.1")
    # 平台（Render / Railway / Fly）通常注入 PORT，优先用它的
    port = int(os.getenv("ALGOLENS_PORT") or os.getenv("PORT") or "8000")
    reload_flag = os.getenv("ALGOLENS_RELOAD", "0") == "1"

    # 必须和 main.py 用同一套路径逻辑，否则容器里会打印"未找到前端"的假警报
    dist_dir = Path(
        os.getenv("ALGOLENS_DIST")
        or str(Path(__file__).resolve().parents[2] / "frontend" / "dist")
    )
    dist = dist_dir / "index.html"
    if dist.exists():
        print(f"[algolens] 同时托管前端产物：{dist_dir}")
        print(f"[algolens] 打开 http://{host}:{port}")
    else:
        print(f"[algolens] 未找到前端产物（{dist_dir}），只提供 API")
        print("[algolens] 本地构建：cd frontend && pnpm build")
        print(f"[algolens] 接口文档：http://{host}:{port}/docs")

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload_flag,
        log_level="info",
    )


if __name__ == "__main__":
    main()
