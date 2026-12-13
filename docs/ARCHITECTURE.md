# AlgoLens — 技术架构文档

> 版本：v0.1（阶段 1 交付）
> 关联：PRD.md · DESIGN_SYSTEM.md · ROADMAP.md

---

## 1. 总览

```
┌──────────────────────────────────────────────────────────────┐
│  Browser                                                     │
│  React 19 + TS + Vite + Tailwind v4 + Framer Motion           │
│                                                              │
│  pages/AlgorithmPage                                         │
│    ├─ VisualizationPanel  ←(state)──┐                        │
│    ├─ PlaybackBar        ←(cursor)──┤                        │
│    ├─ CodeView (Monaco)  ←(line)────┤                        │
│    └─ StepPanel                     │                        │
│                       usePlayer ────┘  (纯游标状态机)         │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTP JSON
┌───────────────────────────▼──────────────────────────────────┐
│  FastAPI                                                     │
│  POST /api/v1/algorithms/{slug}/run                          │
│    → validation (Pydantic params)                            │
│    → executor: 真实 Python 算法 + Tracer 逐步记录             │
│    → RunResponse { meta, code, steps[], result }             │
└──────────────────────────────────────────────────────────────┘
```

**关键分工**：
- **Python 拥有唯一真相**：算法怎么执行、每步状态是什么、当前源码行是多少，全部由后端决定。
- **前端不做任何算法推测**：只消费 `steps[]`，按 `cursor` 渲染第 i 帧。
- **播放器与算法无关**：`usePlayer` 只认识 `steps.length`，不认识"冒泡"或"快排"。

---

## 2. 技术选型与理由

| 层 | 选型 | 理由 | 被否决的方案 |
|---|---|---|---|
| 前端框架 | React 19 + TypeScript | 生态成熟、Monaco/Framer 兼容最好、团队心智负担低 | Svelte（生态小）、Vue（Monaco 集成一般） |
| 构建 | Vite 7 | 冷启动快、天然代码分割 | Next.js（本项目无 SSR/SEO 强需求，反而增加复杂度） |
| 样式 | Tailwind v4 + CSS 变量 | v4 的 `@theme` 直接产出 design token，无需 config 文件 | CSS-in-JS（运行时开销、主题切换麻烦） |
| 动画 | Framer Motion | 布局动画（柱宽变化、节点重排）是刚需，`layout` 属性省一半代码 | 纯 CSS（无法做 layout 补间）、GSAP（未 React 化） |
| 代码展示 | Monaco Editor（只读、懒加载） | 用户明确要求；语法高亮、行高亮 API 成熟 | Shiki（更轻但需自己实现行号/滚动/高亮层） |
| 路由 | React Router 7（data router） | 官方、支持 loader、对静态部署友好 | TanStack Router（类型更好但生态新） |
| 后端 | FastAPI + Pydantic v2 | 与 Pydantic 的 step 协议天然契合；自动 OpenAPI 文档 | Django（重）、Flask（校验弱） |
| 测试 | Pytest + Vitest | 各自生态标准 | — |
| 图表 | 手写 SVG | 复杂度曲线只有 5 条线，引 chart 库为 80KB 付 5 行的功能 | Recharts / ECharts |

**依赖纪律**：v1 运行时依赖控制在 **12 个**以内（react, react-dom, react-router, tailwind, framer-motion, monaco-editor, clsx, lucide-react + 构建期若干）。不引入状态管理库、不引入 UI 组件库、不引入图表库。

---

## 3. 关键架构决策（ADR）

### ADR-001：生产环境单进程（FastAPI 托管前端构建产物）

- **背景**：这是课程大作业，评审需要"一条命令跑起来"；同时要求前后端分离架构。
- **决策**：开发期双进程（Vite 5173 + FastAPI 8000，Vite proxy `/api`）；生产期 `python -m app` 单进程，FastAPI 挂载 `frontend/dist` 并对未知路径回落到 `index.html`。
- **后果**：`pip install -r requirements.txt` + `python -m app` 即可演示；同时保留标准前后端分离的目录与职责。

### ADR-002：Step 采用**全量快照**，不用增量 diff

- **决策**：每个 step 携带完整 `state`，不携带"相对上一步做了什么"。
- **理由**：需求明确要求"每一步都可以独立恢复状态"；回退、跳转、分享某一步都因此变成 O(1)。教学场景数组规模 ≤ 100，快照成本可接受。
- **代价**：payload 随步数线性增长 → 用 `max_steps` 上限 + gzip + （可选）前端分片加载兜底。
- **否决**：diff 方案省流量，但前端需要重放才能得到某帧，回退复杂度上升，违背核心需求。

### ADR-003：`code_line` 由 `sys._getframe()` 自动捕获，**禁止手写行号**

- **决策**：Tracer 的每个公开方法在内部读取调用者的 `f_lineno`，减去函数起始行，得到相对行号；展示的源码用 `inspect.getsource()` 取同一函数。
- **理由**：手写行号必然随代码改动漂移，而"代码-状态不同步"是本产品最致命的 bug。自动捕获让漂移不可能发生。
- **守卫**：`test_code_line_integrity` 对每个算法断言 `code.lines[line-1]` 包含预期的 tracer 调用符号。
- **风险**：装饰器会改变 `co_firstlineno` 的语义 → 用 `ast` 定位真实的 `def` 行计算偏移。

### ADR-004：播放器是**纯游标状态机**，不持有定时器真相

- **决策**：`usePlayer` 内部只有 `{ cursor, playing, speed }`；`playing` 为真时由 `requestAnimationFrame` 循环按"累计时间 ≥ stepDuration"推进 `cursor`。
- **理由**：单步、回退、跳转、暂停全是对 `cursor` 的同步操作；只有自动播放需要时钟。这样回退是免费的，且不会出现"暂停后定时器还在跑"的经典 bug。
- **细节**：`stepDuration = baseDuration / speed`；`baseDuration` 默认 420ms；切换速度时保留已累计时间比例，避免卡顿。

### ADR-005：`CodeView` 抽象层，Monaco 可替换

- **决策**：页面只依赖 `<CodeView lines activeLine />`，内部实现为 `MonacoView`（懒加载，仅注册 python 语言 + 只读 + 无 minimap + 关闭 worker 过多特性）。
- **理由**：Monaco 单独 chunk 约 900KB（gzip 后），首屏不该承担。懒加载 + Suspense 骨架屏，进入详情页后才拉取。若后续包体仍不可接受，可在不改页面代码的前提下换成 Shiki 实现。

### ADR-006：不引入全局状态库

- **决策**：`usePlayer` 用 `useReducer`；跨组件共享走一个 `PlayerProvider`（Context 只放 dispatch 与少量派生值）。
- **理由**：状态总量极小（cursor/playing/speed + steps），Redux/Zustand 属于过度设计。

### ADR-007：后端不计算图布局

- **决策**：`GraphState` 只描述拓扑（nodes/edges/权重），坐标由前端按确定性算法生成（小图用分层布局，稍大用固定种子的力导向一次求解后缓存）。
- **理由**：布局是纯展示问题，属于前端职责；放到后端会让 Python 代码混入视觉逻辑，也破坏"同目录多形态复用"。

### ADR-008：主题用 CSS 变量 + `data-theme`，内联脚本防闪烁

- **决策**：`:root` 定义语义 token，`[data-theme="dark"]` 覆盖；`<head>` 内联 20 行脚本在首次绘制前读取 localStorage / `prefers-color-scheme` 并打上属性。
- **理由**：CSS 变量切换是纯 GPU 合成属性，零重排；内联脚本避免"先白后黑"闪屏。

### ADR-009：为 Tauri 预留（不实现）

- **决策**：所有请求走 `services/http.ts` 的单一 `baseURL`；不依赖 `window.location.origin` 硬编码；不使用 Service Worker。
- **理由**：Tauri 下前端跑在 `tauri://localhost`，后端是 sidecar，跨源问题集中在一个文件里解决。

---

### ADR-010：自定义代码区在**子进程**里执行，不在请求线程里 exec

- **决策**：用户代码由 `python -m app.playground.child` 在独立子进程里跑，
  父进程只负责喂 stdin、等超时、校验 JSON。子进程内：`RLIMIT_AS`（POSIX）、
  导入白名单、`print` 重定向、步数与墙钟双重预算。
- **理由**：
  1. `sys.settrace` 只能打断 Python 层，拦不住 `time.sleep(100)` / `sum(range(10**9))`，
     只有进程能被打断；
  2. 内存上限只能设在子进程上，设在自己身上会把整个服务拖死；
  3. 用户代码把解释器搞崩时，死的应该是子进程。
- **代价**：每次执行 +80ms 进程启动；结果必须过一遍 JSON + Pydantic 校验
  （这一步反而成了协议护栏：子进程发错字段会被 500 挡住，而不是把脏数据推给前端）。
- **中断信号用 `BaseException` 子类**：用户代码里最常见的 `except Exception`
  不能把"预算用尽"吞掉，否则执行停不下来。
- **没有解决**：这不是真沙箱。反射绕过、CPU 侧信道、输出信道都在防护之外，
  公开部署靠并发 2 + 每 IP 每分钟 20 次兜底。要更强隔离得换容器。

细节见 [PLAYGROUND.md](./PLAYGROUND.md)。

---

## 4. 目录结构

```
E:\126\
├── docs\
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DESIGN_SYSTEM.md
│   └── ROADMAP.md
├── frontend\
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── src\
│       ├── main.tsx
│       ├── App.tsx
│       ├── router.tsx
│       ├── styles\
│       │   ├── tokens.css        # 设计 token（唯一颜色来源）
│       │   ├── base.css          # reset + 排版基线
│       │   └── motion.css        # 动效变量 + reduced-motion 兜底
│       ├── components\
│       │   ├── ui\               # Button Input Select Tabs Tooltip Modal Badge Skeleton Segmented Switch
│       │   ├── layout\           # SiteHeader SiteFooter Container PageShell StickyStage
│       │   └── feedback\         # EmptyState ErrorState ErrorBoundary Toast
│       ├── features\
│       │   ├── algorithms\       # api.ts AlgorithmCard AlgorithmGrid AlgorithmHeader ComplexityTable CustomInputPanel RelatedAlgorithms
│       │   ├── visualization\    # registry.ts ArrayVisualizer StackVisualizer QueueVisualizer
│       │   │                     # TreeVisualizer GraphVisualizer LinkedListVisualizer
│       │   │                     # primitives\ Bar Cell PointerBracket RegionBracket Node Edge
│       │   ├── player\           # usePlayer.ts PlayerProvider.tsx PlaybackBar.tsx keyboard.ts
│       │   ├── code\             # CodeView.tsx MonacoView.tsx monacoSetup.ts
│       │   ├── steps\            # StepPanel.tsx VariablesPanel.tsx StepTimeline.tsx
│       │   ├── theme\            # ThemeProvider.tsx ThemeToggle.tsx useTheme.ts
│       │   └── search\           # CommandPalette.tsx
│       ├── pages\                # HomePage CatalogPage AlgorithmPage NotFoundPage
│       ├── services\             # http.ts algorithms.ts
│       ├── types\                # step.ts algorithm.ts api.ts
│       ├── lib\                  # cn.ts format.ts invariants.ts
│       └── hooks\                # useKeyboard useMediaQuery useLocalStorage useResizeObserver
├── backend\
│   ├── app\
│   │   ├── __main__.py           # python -m app
│   │   ├── main.py               # create_app()
│   │   ├── core\                 # config.py errors.py logging.py limits.py
│   │   ├── api\
│   │   │   ├── router.py
│   │   │   ├── deps.py
│   │   │   └── routes\           # algorithms.py runs.py meta.py health.py
│   │   ├── schemas\              # step.py algorithm.py run.py errors.py
│   │   ├── algorithms\
│   │   │   ├── base.py           # Tracer / AlgorithmSpec / ParamModel
│   │   │   ├── registry.py       # slug → spec
│   │   │   ├── sorting\          # bubble.py selection.py insertion.py quick.py merge.py
│   │   │   ├── searching\        # binary.py
│   │   │   ├── structures\       # stack.py queue.py
│   │   │   ├── graphs\           # bfs.py
│   │   │   └── content\          # 教学文案（与实现分离）
│   │   └── services\             # executor.py catalog.py validation.py
│   ├── tests\                    # test_step_contract.py test_code_line.py test_api.py
│   ├── pyproject.toml
│   └── requirements.txt
└── scripts\
    ├── dev.ps1                   # 同时起 Vite 与 uvicorn
    └── build.ps1                 # 构建前端 + 打包后端
```

**约束**：单文件不超过 300 行；`features/` 内部不允许跨 feature 直接 import（只能通过 `types/` 与 `services/`）。

---

## 5. 统一 Step 协议

### 5.1 Pydantic 定义（`backend/app/schemas/step.py`）

```python
from __future__ import annotations
from enum import Enum
from typing import Annotated, Literal, TypeAlias
from pydantic import BaseModel, ConfigDict, Field

Cell: TypeAlias = int | float | str


class EventType(str, Enum):
    INIT = "init"
    COMPARE = "compare"
    SWAP = "swap"
    WRITE = "write"
    ACCESS = "access"
    PIVOT = "pivot"
    RANGE = "range"
    MARK_SORTED = "mark_sorted"
    PUSH = "push"
    POP = "pop"
    ENQUEUE = "enqueue"
    DEQUEUE = "dequeue"
    VISIT = "visit"
    RELAX = "relax"
    RECURSE = "recurse"
    RETURN = "return"
    DONE = "done"


class HighlightKind(str, Enum):
    ACTIVE = "active"
    COMPARE = "compare"
    SWAP = "swap"
    PIVOT = "pivot"
    SORTED = "sorted"
    VISITED = "visited"
    FRONTIER = "frontier"
    PATH = "path"
    MUTED = "muted"


class Highlight(BaseModel):
    """target 是语义地址，不用数字下标，以便跨形态复用：
    array[3] / stack[top] / node:n2 / edge:n1-n2 / cell:2,4
    """
    target: str
    kind: HighlightKind


class Region(BaseModel):
    lo: int
    hi: int           # 闭区间
    label: str | None = None


# ── 六种数据形态 ────────────────────────────────────────────
class ArrayState(BaseModel):
    kind: Literal["array"] = "array"
    items: list[Cell]
    regions: list[Region] = Field(default_factory=list)
    aux: list[Cell] | None = None          # 归并排序的辅助数组


class StackState(BaseModel):
    kind: Literal["stack"] = "stack"
    items: list[Cell]
    top: int | None = None                 # 栈顶下标；None = 空栈


class QueueState(BaseModel):
    kind: Literal["queue"] = "queue"
    items: list[Cell]
    head: int = 0
    tail: int = -1


class ListNode(BaseModel):
    id: str
    value: Cell
    next: str | None = None


class LinkedListState(BaseModel):
    kind: Literal["linked-list"] = "linked-list"
    nodes: list[ListNode]
    head: str | None = None
    pointers: dict[str, str] = Field(default_factory=dict)   # {"cur": "n3"}


class TreeNode(BaseModel):
    id: str
    value: Cell
    left: str | None = None
    right: str | None = None
    parent: str | None = None


class TreeState(BaseModel):
    kind: Literal["tree"] = "tree"
    nodes: list[TreeNode]
    root: str | None = None
    order: list[str] = Field(default_factory=list)


class GraphNode(BaseModel):
    id: str
    label: str


class GraphEdge(BaseModel):
    u: str
    v: str
    weight: float | None = None


class GraphState(BaseModel):
    kind: Literal["graph"] = "graph"
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    distances: dict[str, float | None] = Field(default_factory=dict)
    # 无坐标：布局由前端计算（ADR-007）


State: TypeAlias = Annotated[
    ArrayState | StackState | QueueState | LinkedListState | TreeState | GraphState,
    Field(discriminator="kind"),
]


class Step(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int = Field(ge=1, description="1 起，连续递增")
    event_type: EventType
    code_line: int = Field(ge=1, description="相对 code.lines 的 1 起行号")
    description: str = Field(min_length=1, max_length=200)
    state: State
    highlights: list[Highlight] = Field(default_factory=list)
    variables: dict[str, Cell | None] = Field(default_factory=dict)


class CodeBlock(BaseModel):
    language: Literal["python"] = "python"
    lines: list[str]


class RunResponse(BaseModel):
    slug: str
    code: CodeBlock
    steps: list[Step]
    result: dict
    total_steps: int
    truncated: bool
    duration_ms: float
```

### 5.2 六种 state 形态

```python
ArrayState        items + span + aux      # 排序 / 查找
StackState        items + top             # 栈：只有栈顶是活动位置
QueueState        items + head            # 队列：队首出、队尾进
LinkedListState   nodes + head + pointers # 链表：命名指针 prev/cur/next
TreeState         nodes + root + layout   # 树：中序布局（BST）/ 层序布局（堆）
                  + array                 #   堆额外给数组视图
GraphState        nodes + edges + status  # 图：节点状态、距离表、前驱、待处理集合
                  + distances + parents
                  + frontier + path
MatrixState       rows + row_labels       # 二维表：DP 的 dp[i][j] / dict 键值表
                  + col_labels + truncated #   自定义代码区引入（见 ADR-010）
```

前端 `features/visualization/Visualizer.tsx` 按 `state.kind` 分发到对应渲染器。
**新增形态 = 加一个 schema 成员 + 注册一个渲染器**，页面与播放器都不用改。

树的坐标由前端计算（ADR-007），后端只给拓扑 + 一个 `layout` 提示：

| layout | 用于 | 横坐标来源 |
|---|---|---|
| `inorder` | BST | 中序遍历序号，画出来天然有序 |
| `level` | 堆 | 层内槽位，与数组下标一一对应 |

**图布局必须是确定性的**（`features/visualization/graphLayout.ts`）。
如果每次刷新节点位置都变，学生就无法跟踪"这个节点刚才是怎么被访问的"。
所以不用随机初始位置，而是按节点顺序均匀排在圆周上，再用 Fruchterman-Reingold
力模型迭代 320 轮松弛：同一张图 + 同一个节点顺序 → 永远得到同一个布局。

审计脚本会连刷三次同一个页面，断言节点坐标完全一致。

**不变量（测试强制）**：
- 堆的 `array` 视图由记录器从节点推导，算法不能手工维护——两份数据迟早不一致。
- 节点类算法里不允许出现"只改状态、不出步骤"的 tracer 调用（如 `make_node`），
  否则 UI 上会出现无法解释的跳跃。创建与挂载必须合成一步。

### 5.3 不变量（测试强约束）

| # | 不变量 |
|---|---|
| I1 | `steps[0].event_type == INIT`，`steps[-1].event_type == DONE` |
| I2 | `steps[i].step == i + 1`，连续无缺口 |
| I3 | 每个 `state` 是完整快照，删掉 `steps[0..i-1]` 后仍能渲染第 i 帧 |
| I4 | `1 <= code_line <= len(code.lines)` |
| I5 | `code.lines[code_line - 1]` 必须包含产生该 step 的 tracer 调用（如 `t.compare(`） |
| I6 | `event_type == SWAP` 的相邻两帧，`items` 确实发生了对应位置交换（由算法自检） |
| I7 | `variables` 的键集合 ⊆ 该算法声明的变量白名单 |
| I8 | 序列化后 `total_steps == len(steps)`，且 JSON 可被前端类型反序列化 |

### 5.3 前端类型镜像（`frontend/src/types/step.ts`）

手写镜像 + **golden fixture 双向校验**（不引代码生成，避免额外依赖）：

- `backend/tests/fixtures/bubble_sort_golden.json` 由 pytest 生成；
- `frontend/src/types/step.test.ts` 用 vitest 读取同一文件做结构断言（字段齐全、discriminant 正确）。

---

## 6. 执行器与 Tracer

### 6.1 算法代码形态

算法内部**只调用 tracer**，不关心序列化：

```python
# backend/app/algorithms/sorting/bubble.py
from app.algorithms.base import Tracer
from app.schemas.step import EventType, Highlight, HighlightKind


def bubble_sort(items: list[int], t: Tracer) -> None:
    n = len(items)
    t.init(items, "初始数组，准备开始第一轮冒泡")

    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            t.compare(
                j, j + 1,
                f"比较 a[{j}]={items[j]} 与 a[{j + 1}]={items[j + 1]}",
                variables={"i": i, "j": j, "swapped": swapped},
            )
            if items[j] > items[j + 1]:
                items[j], items[j + 1] = items[j + 1], items[j]
                t.swap(j, j + 1, "前者更大，交换两者",
                       variables={"i": i, "j": j, "swapped": swapped})
                swapped = True

        t.mark_sorted(n - 1 - i, f"第 {i + 1} 轮结束，a[{n - 1 - i}] 已就位")

        if not swapped:
            t.emit(EventType.DONE, "本轮没有发生交换，数组已经有序，提前结束")
            return

    t.done("排序完成")
```

### 6.2 Tracer 实现要点

```python
class Tracer:
    def __init__(self, fn: Callable, max_steps: int = 2000) -> None:
        self._fn = fn
        self._max = max_steps
        self._steps: list[Step] = []
        self._truncated = False
        # 1) 取源码并 dedent
        src = textwrap.dedent(inspect.getsource(fn))
        self.code_lines = src.splitlines()
        # 2) 用 ast 定位真实 def 行，规避装饰器偏移
        self._def_offset = _find_def_line(src)
        self._file_first = fn.__code__.co_firstlineno

    # 每个公开方法第一行都取调用者行号（此处 _getframe(1) = 算法函数帧）
    def compare(self, a: int, b: int, desc: str, **kw) -> None:
        self._emit(EventType.COMPARE, sys._getframe(1).f_lineno, desc, **kw)
```

- **行号换算**：`code_line = f_lineno - self._def_offset + 1`
- **截断策略**：达到 `max_steps` 时停止记录并置 `truncated=True`，追加一条 `DONE` 说明"步骤过多已截断"，保证 I1 仍成立
- **异常策略**：算法内部抛错 → 由 executor 捕获转 500 并记录 trace_id，不把堆栈返回前端

### 6.3 参数校验

每个算法声明自己的参数模型，`executor` 负责调用：

```python
class ArrayParams(BaseModel):
    items: list[int] = Field(min_length=2, max_length=100)
    item_min: int = -999
    item_max: int = 999

PARAMS = ArrayParams
```

`POST /run` 的 body 为 `{"params": {...}, "options": {...}}`，executor 用 `PARAMS.model_validate` 校验，失败转 422 + 字段级错误。

---

## 7. API 契约

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/v1/health` | `{"status":"ok","version":"0.1.0"}` |
| GET | `/api/v1/meta` | 分类列表、难度枚举、限值 |
| GET | `/api/v1/algorithms` | 摘要列表（不含 steps，供卡片/搜索） |
| GET | `/api/v1/algorithms/{slug}` | 详情（content + code + 默认参数示例） |
| POST | `/api/v1/algorithms/{slug}/run` | 执行并返回 `RunResponse` |

### 请求

```json
{ "params": { "items": [5, 2, 8, 1, 9] }, "options": { "max_steps": 2000 } }
```

### 错误统一格式

```json
{
  "error": {
    "code": "INPUT_TOO_LARGE",
    "message": "数组长度不能超过 100",
    "field": "params.items",
    "hint": "请减少元素数量后重试"
  }
}
```

错误码：`NOT_FOUND` / `VALIDATION_ERROR` / `INPUT_TOO_LARGE` / `STEP_LIMIT_EXCEEDED` / `INTERNAL_ERROR`。

### 限值

| 项 | 值 |
|---|---|
| 数组长度 | 2–100 |
| 图节点数 | 2–20（P2） |
| `max_steps` | 1–5000，默认 2000 |
| 请求体 | 64KB |
| 超时 | 5s（算法执行）/ 8s（前端） |

---

## 8. 数据流时序

```
用户点「运行」
  → AlgorithmPage 用 params 组装 RunRequest
  → POST /api/v1/algorithms/quick-sort/run
  → FastAPI: validate → executor.run(spec, params)
      → Tracer 逐条记录 Step（含全量 state 与 code_line）
  → RunResponse
  → setSteps(resp.steps); player.reset(); player.play()
  → usePlayer 的 rAF 循环推进 cursor
  → 渲染链路（同一 cursor 派生，保证原子一致）：
       cursor → steps[cursor].state        → VisualizationPanel
       cursor → steps[cursor].code_line    → CodeView.activeLine
       cursor → steps[cursor].description  → StepPanel
       cursor → steps[cursor].variables    → VariablesPanel
       cursor → (cursor+1)/total           → PlaybackBar
```

**一致性保证**：所有面板从**同一个 `cursor`** 派生，禁止各自维护局部索引。这是"四者同步"的架构级保障。

---

## 9. 测试策略

| 层 | 工具 | 覆盖 |
|---|---|---|
| 协议契约 | Pytest | I1–I8 逐条断言（对每个算法参数化跑） |
| 代码行完整性 | Pytest | I5：解析源码行，断言包含 tracer 调用 |
| 算法正确性 | Pytest | 输出结果 == `sorted(items)`；边界（空、单元素、全相同、逆序、已排序） |
| 播放器 | Vitest | reducer 纯函数：next/prev/reset/jump 在各边界的行为；速度变更不丢进度 |
| 组件 | Vitest + Testing Library | PlaybackBar 在 0/末尾时按钮禁用态 |
| 端到端 | 手动 + （可选）Playwright | Phase 2 起每个页面截图验收 |

**不做**：为动画像素做快照测试（脆弱、收益低）。

---

## 10. 性能预算

| 指标 | 目标 |
|---|---|
| 首屏 JS（首页） | ≤ 180KB gzip |
| 详情页额外 JS（含 Monaco 懒加载） | ≤ 900KB gzip，且不阻塞首屏 |
| `/run` 响应（100 元素 / 2000 步） | ≤ 300KB gzip |
| 动画帧率 | ≥ 55fps（100 根柱子） |
| 交互响应 | ≤ 100ms |

**手段**：路由级 `lazy()`、Monaco 动态 import、step 响应 gzip（FastAPI `GZipMiddleware`）、柱状图用 `<rect>` 而非 DOM div（100 个节点内可控）、避免在动画帧内触发 React 重渲染（用 Framer 的 `animate` 驱动，`cursor` 变化只切 class）。

---

## 11. 技术风险登记

| # | 风险 | 概率 | 影响 | 缓解 |
|---|---|---|---|---|
| R1 | `code_line` 与展示源码错位 | 中 | **致命**（同步失效） | ADR-003 自动捕获 + I5 测试 |
| R2 | step payload 过大导致卡顿 | 中 | 高 | 快照 + 上限 + gzip + 骨架屏 |
| R3 | Monaco 包体与主题同步 | 高 | 中 | 懒加载 + `defineTheme` 从 token 生成 |
| R4 | 中文字体加载慢/闪烁 | 高 | 中 | 自托管 + `font-display: swap` + 子集化 |
| R5 | 双进程开发体验（端口/CORS） | 高 | 低 | Vite proxy + `scripts/dev.ps1` |
| R6 | Tauri 打包 Python 后端（sidecar） | 高 | 高 | **推迟到 Phase 7，且作为可选**；届时用 PyInstaller 打包 + `externalBin` |
| R7 | 图布局不稳定（每次刷新变化） | 中 | 中 | 固定种子 + 首次布局缓存 |
| R8 | 视觉验收缺浏览器自动化 | 高 | 中 | 见 §12 |
| R9 | 递归类算法 step 数爆炸（快排最坏） | 中 | 中 | 上限截断 + 输入规模限制 + 提示 |
| R10 | 大作业评审只给单文件/单命令 | 中 | 高 | ADR-001 单进程模式 + 一键脚本 |

---

## 12. 已知约束（需你确认）

1. **会话内没有浏览器工具**：无法自动打开页面截图。视觉验收可选两条路：
   - (a) 我安装 Playwright + Chromium（约 150MB，需网络），用脚本截图后我逐张检查；
   - (b) 我给出本地启动命令，你截图或直接看，我根据你的反馈迭代。
2. **本机已有 Node/pnpm** 未验证；Phase 2 开工前需确认 `node -v`、`pnpm -v` 可用。
3. **Python 版本**需 ≥ 3.11（Pydantic v2 + `Literal` 判别联合）。

> 2026-12-07 更新：Node 24.21 / pnpm 12.10 已确认可用；Playwright 改用系统已安装的 Chrome
> （`channel: 'chrome'`），跳过 150MB 内核下载。**Python 解释器有个坑**：PATH 上的 `python` 是
> MSYS2 版（3.14，无 pip），真正可用的是 `D:\python\python.exe`（3.13.13）。后端因此使用独立
> venv：`backend/.venv`，所有命令都必须显式走 `backend\.venv\Scripts\python.exe`，避免在评审机器上
> 出现 `ModuleNotFoundError`。

---

## 13. 同步可靠性：`code_line` 为什么不会错位

这是全项目唯一"错了也不报错"的地方——行号错一格，页面照常渲染，只是高亮停在了错误的行上。因此不能靠单一机制，而是**五层防御**，任何一层单独失效，其余层都能挡住。

### L0 原则：行号是执行事实，不是配置

行号**永远不由人写**。算法源码里没有 `line=7` 这种字面量。一旦允许手写，它就变成了需要人维护的第二份真相，必然漂移。

### L1 捕获：从调用栈上取真实行号

```python
def compare(self, a: int, b: int, desc: str, **kw) -> None:
    self._emit(EventType.COMPARE, sys._getframe(1).f_lineno, desc, **kw)
```

`sys._getframe(1)` 取的是**调用 tracer 的那一帧**，也就是算法函数体本身。所以行号天然等于"这一行代码",不存在第二来源。

**约束**：每个公开方法必须在**方法体第一行**取帧，且算法必须**直接调用** tracer（不能包一层 helper，否则取到的是 helper 的行）。

### L2 源码：发过去的就是跑过的那段

响应里的 `code.lines` 由 `inspect.getsource(fn)` + `textwrap.dedent` 生成，与执行的是**同一段文本**。行号报的是相对该片段的 1 起偏移，不是文件绝对行。这样：

- 文件顶部加几行 import，行号不变；
- 算法被移动到别的文件，行号不变；
- 前端渲染的代码与实际执行的代码，永远是同一份。

### L3 校正：装饰器与缩进造成的偏移

`co_firstlineno` 在带装饰器时指向装饰器行而非 `def` 行，直接相减会整体错位。用 AST 定位真实的 `def` 行再算偏移：

```python
def _find_def_line(src: str) -> int:
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return node.lineno
    raise ValueError('未找到函数定义')
```

### L4 测试护栏：写错就让 CI 红

对**每个算法 × 3 组输入**跑一遍，断言：

```python
for step in resp.steps:
    assert 1 <= step.code_line <= len(resp.code.lines)
    line = resp.code.lines[step.code_line - 1]
    assert any(tok in line for tok in TRACER_TOKENS)   # t.compare( / t.swap( / t.emit( ...
```

再加一条"引用覆盖率"：该算法的源码里每个 tracer 调用行，至少被一个 step 引用到。**改了代码却忘了改调用，测试直接失败**，而不是等到用户发现高亮不对。

### L5 前端防御：不越界、不猜

`CodeView` 只接受 `1 <= activeLine <= lines.length`；越界时不高亮、不崩溃，并上报一条 `code_line_out_of_range` 埋点。前端**绝不根据事件类型去推断行号**——推断就是把 L1–L4 的成果重新变成猜测。

### 体验层：同步"看起来"也要对

机制正确不代表观感正确。四条规则：

| 场景 | 做法 |
|---|---|
| 步骤切换 | 高亮与柱体动画**同一帧启动**（同一个 `cursor`），不允许"代码先亮、动画后动" |
| 当前行在可视区外 | 平滑滚动到居中；但**用户手动滚动后 3s 内暂停跟随**，不抢滚动条 |
| 高亮样式 | 背景 10% accent 淡入 160ms + 左侧 2px 竖条 220ms 位移，不做闪烁 |
| 快速连点 | 高亮与动画都可中断，从当前值续接，不排队、不抖动 |

### 失效边界（诚实说明）

- 若算法通过 `exec` / 动态生成代码运行，`inspect.getsource` 失效 → 本项目不这样做。
- 若 tracer 被包在多层 helper 里调用，`_getframe(1)` 会取到 helper 的行 → 用 L4 覆盖率测试立刻发现。
- 若算法代码与前端展示的代码来源不同（例如前端硬编码了一份代码）→ 违反 L2，禁止。

**结论**：不是"尽量对齐"，而是让错位**在结构上不可能发生**，并让残余风险在测试阶段暴露。
