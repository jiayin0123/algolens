from __future__ import annotations

import os

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.core.errors import register_error_handlers

# backend/app/main.py → backend/app → backend → 仓库根
ROOT = Path(__file__).resolve().parents[2]
# 容器里目录结构和本地不同，用环境变量可以指到任意位置
DIST = Path(os.getenv("ALGOLENS_DIST", str(ROOT / "frontend" / "dist")))


def mount_frontend(app: FastAPI) -> bool:
    """如果前端已经构建过，就用同一个进程托管它。

    这样评审只需要 `python -m app` 一条命令，不必额外装 Node、起第二个服务。
    开发期仍然走 Vite（它自己有代理），这个挂载只在 dist 存在时生效。
    """
    if not (DIST / "index.html").exists():
        return False

    assets = DIST / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    # 根目录下的散装文件（favicon、robots 等）逐个放行，其余路径回落到 index.html
    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        # /api 下的未知路径不该落到前端，交给 404 处理器
        if full_path.startswith("api/"):
            return JSONResponse(
                status_code=404,
                content={
                    "error": {
                        "code": "NOT_FOUND",
                        "message": f"没有这个接口：/{full_path}",
                        "field": None,
                        "hint": "接口清单见 /docs",
                    }
                },
            )

        candidate = (DIST / full_path).resolve()
        # 防目录穿越：解析后的路径必须仍在 dist 之内
        if full_path and candidate.is_file() and DIST.resolve() in candidate.parents:
            return FileResponse(candidate)

        return FileResponse(DIST / "index.html")

    return True


def create_app() -> FastAPI:
    app = FastAPI(
        title="AlgoLens API",
        version="0.1.0",
        description="算法执行与步骤记录服务。前端只消费 steps[]，不做任何算法推断。",
    )

    # steps 数组比较大，gzip 能压掉 70% 以上
    app.add_middleware(GZipMiddleware, minimum_size=1024)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)
    app.include_router(api_router, prefix="/api/v1")

    # 必须在 API 路由之后挂载，否则所有路径都会被前端吞掉
    app.state.serves_frontend = mount_frontend(app)
    return app


app = create_app()