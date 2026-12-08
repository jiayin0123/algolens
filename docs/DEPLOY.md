# AlgoLens 部署说明

三层选择，从简到繁。**课程验收用第一种就够**。

---

## 一、单进程（推荐，也是验收形态）

```powershell
# 一次性准备
D:\python\python.exe -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd frontend; pnpm install; pnpm build

# 启动
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
# 或
cd backend; .\.venv\Scripts\python.exe -m app
```

打开 `http://127.0.0.1:8000`，API 文档在 `/docs`。

**关键约定**：`backend/app/main.py` 检测到 `frontend/dist/index.html` 存在时，会把整个前端挂上去，
并且对所有未知路径回落到 `index.html`（SPA 深链接可直接刷新）。API 路由优先，不会被吞。

交付时**必须包含 `frontend/dist/`**，否则拿到压缩包的人还要装 Node。

---

## 二、前后端分离

| 部分 | 托管 | 说明 |
|---|---|---|
| `frontend/dist` | Cloudflare Pages / GitHub Pages / Netlify | 纯静态，全球 CDN，免费 |
| `backend` | Render / Fly.io / 任意 VPS | 需要跑 Python 进程 |

前端构建时指定 API 地址：

```powershell
$env:VITE_API_BASE = 'https://your-api.example.com/api/v1'
pnpm build
```

后端需要放行前端域名：

```powershell
$env:ALGOLENS_CORS_ORIGINS = 'https://your-site.pages.dev'
```

**注意**：免费层的 Python 服务普遍会休眠（Render 15 分钟无请求就停，冷启动 30 秒以上）。
演示前先访问一次 `/api/v1/health` 把它唤醒。

---

## 三、容器

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY frontend/dist/ ./frontend/dist/
WORKDIR /app/backend
ENV ALGOLENS_HOST=0.0.0.0
EXPOSE 8000
CMD ["python", "-m", "app"]
```

镜像里不需要 Node——前端产物在构建阶段就生成了。

---

## 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ALGOLENS_HOST` | `127.0.0.1` | 监听地址；容器内改成 `0.0.0.0` |
| `ALGOLENS_PORT` | `8000` | 监听端口 |
| `ALGOLENS_RELOAD` | `0` | 设为 `1` 开启热重载（仅开发） |
| `ALGOLENS_CORS_ORIGINS` | 本地 5173 / 4173 | 逗号分隔的允许来源 |
| `ALGOLENS_MAX_STEPS` | `2000` | 单次执行最多记录多少帧 |

---

## 上线前的检查清单

- [ ] `frontend/dist` 已构建且未过期（改了文案或算法要重新 build）
- [ ] `ALGOLENS_CORS_ORIGINS` 包含实际域名
- [ ] 中文字体子集已随 build 重新生成（`build` 会自动跑，检查控制台有没有 `[fonts]` 输出）
- [ ] `curl /api/v1/health` 返回 `{"status":"ok"}`
- [ ] 任意算法页刷新一次，确认深链接不 404