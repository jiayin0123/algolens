# 多阶段构建：先在 Node 阶段把前端编译成静态文件，再拷进 Python 镜像。
# 最终镜像只含 Python + dist，运行期不需要 Node。

# ── 阶段一：构建前端 ──────────────────────────────────
FROM node:22-alpine AS web

WORKDIR /build

# 先只拷依赖清单，依赖没变时可复用缓存层
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN corepack enable && pnpm install --frozen-lockfile

COPY frontend/ ./
RUN pnpm build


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
COPY --from=web /build/dist /app/static
ENV ALGOLENS_DIST=/app/static

# 容器里必须监听 0.0.0.0，否则外部访问不到
ENV ALGOLENS_HOST=0.0.0.0 \
    ALGOLENS_PORT=8000

EXPOSE 8000

# 多数平台会注入自己的 PORT，这里优先用平台的
CMD ["sh", "-c", "python -m app"]