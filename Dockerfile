# 多阶段构建：先在 Node 阶段把前端编译成静态文件，再拷进 Python 镜像。
# 最终镜像只含 Python + dist，运行期不需要 Node。

# ── 阶段一：构建前端 ──────────────────────────────────
FROM node:22-alpine AS web

WORKDIR /build

# 先只拷依赖清单，依赖没变时可复用缓存层
COPY frontend/package.json frontend/pnpm-lock.yaml ./frontend/
WORKDIR /build/frontend
RUN corepack enable && (pnpm install --frozen-lockfile || pnpm install --no-frozen-lockfile)

# 前端源码 + 构建脚本（build 会调用 ../scripts/prebuild.mjs 做字体子集化；
# 容器里没有 Python，脚本会跳过并沿用仓库里已生成的字体文件）
WORKDIR /build
COPY frontend/ ./frontend/
COPY scripts/ ./scripts/
RUN cd frontend && pnpm build


# ── 阶段二：Python 运行时 ────────────────────────────
FROM python:3.13-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY backend/requirements-prod.txt ./
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY backend/ ./

# 前端产物放到镜像里的固定路径，用环境变量指过去
COPY --from=web /build/frontend/dist /app/static
ENV ALGOLENS_DIST=/app/static

# 容器里必须监听 0.0.0.0，否则外部访问不到。
# 注意：**不要**在这里写 ALGOLENS_PORT —— 它会盖掉平台注入的 PORT，
# 导致应用绑在 8000、平台把流量打到 10000，健康检查永远失败。
# 什么都不设时，app/__main__.py 会依次尝试 PORT → 8000。
ENV ALGOLENS_HOST=0.0.0.0

CMD ["python", "-m", "app"]