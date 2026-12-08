# AlgoLens 部署说明

四种方式，从简到繁。**课程验收用第一种就够**，公网访问用第三种。

---

## 一、单进程本地运行（验收形态）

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
并对所有未知路径回落到 `index.html`（SPA 深链接可直接刷新）。API 路由优先，不会被吞。

---

## 二、改了前端之后

```powershell
cd frontend; pnpm build
```

后端不需要重启——静态文件是每次请求实时读的。

---

## 三、公网部署：Render（免费，已配好）

### 3.1 前置：推到 GitHub

仓库里已经准备好：`Dockerfile`、`render.yaml`、`.dockerignore`、`.gitignore`。

```powershell
cd E:\126
git remote add origin https://github.com/<你的用户名>/algolens.git
git branch -M main
git push -u origin main
```

### 3.2 在 Render 建服务

1. 用 GitHub 账号登录 <https://render.com>
2. **New +** → **Blueprint**
3. 选中刚推的仓库 → Render 读到 `render.yaml` → **Apply**
4. 等构建完成（首次约 3–6 分钟，要装 Node 依赖 + 编译前端 + 装 Python 依赖）

拿到地址：`https://algolens.onrender.com`

### 3.3 免费版的代价

| 项 | 说明 |
|---|---|
| 冷启动 | 15 分钟无访问会休眠，下次打开等 **30–60 秒** |
| 额度 | 每月 750 小时（单实例整天开着约 730 小时，刚好够） |
| 内存 | 512MB，本项目实测占用 < 120MB |

**演示前先打开一次预热**，避免答辩现场干等。

### 3.4 部署后自检

```powershell
curl https://algolens.onrender.com/api/v1/health
# {"status":"ok", ...}

curl -o NUL -w "%{http_code}" https://algolens.onrender.com/algorithms/bubble-sort
# 200（深链接直接打开）
```

---

## 四、VPS + Docker（控制力最强）

```bash
git clone <仓库地址> && cd algolens
docker build -t algolens .
docker run -d --restart=always -p 8000:8000 --name algolens algolens
```

前面放 Caddy 就能自动拿 HTTPS：

```
algolens.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

---

## 五、容器相关的两个坑（已经在代码里处理）

### 5.1 端口必须读平台注入的 `PORT`

Render / Railway / Fly 都会注入 `PORT`，绑错端口会直接判为部署失败。
`backend/app/__main__.py` 的优先级是：`ALGOLENS_PORT` → `PORT` → `8000`。

### 5.2 容器里目录结构和本地不同

本地是 `仓库根/frontend/dist`；容器里前端产物被拷到 `/app/static`。
`main.py` 用 `ALGOLENS_DIST` 覆盖路径，默认值仍是本地结构。

验证脚本（模拟容器布局）：

```powershell
# 先把 frontend/dist 拷到 %TEMP%\algolens-static
backend\.venv\Scripts\python.exe scripts\check_container_layout.py
```

预期输出三条均为 HTTP 200，且两条页面路由返回 HTML 外壳。

---

## 六、环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ALGOLENS_HOST` | `127.0.0.1` | 容器里必须设 `0.0.0.0` |
| `ALGOLENS_PORT` | `8000` | 优先于 `PORT` |
| `PORT` | — | 平台注入的端口 |
| `ALGOLENS_DIST` | `<仓库根>/frontend/dist` | 前端产物路径 |
| `ALGOLENS_RELOAD` | `0` | 设 `1` 开启热重载（仅开发） |

本项目**无数据库、无文件写入**，所有状态都在一次请求内算完，因此不需要持久卷。