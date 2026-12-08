"""运行期配置。默认值面向本地开发，部署时用环境变量覆盖。"""

from __future__ import annotations

import os


def _origins() -> list[str]:
    raw = os.getenv("ALGOLENS_CORS_ORIGINS")
    if raw:
        return [item.strip() for item in raw.split(",") if item.strip()]
    return [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]


class Settings:
    cors_origins: list[str] = _origins()
    # 单次执行最多记录多少步；超出后截断并标记，避免 n=100 时返回几万帧
    max_steps: int = int(os.getenv("ALGOLENS_MAX_STEPS", "2000"))


settings = Settings()
