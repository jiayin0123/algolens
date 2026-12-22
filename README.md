# AlgoLens

交互式算法学习与可视化平台。**代码、状态、动画、讲解由同一份数据驱动**——不是四套东西各跑各的。

![快速排序](frontend/shots/detail-quick.png)

---

## 启动

```powershell
# 一次性准备
D:\python\python.exe -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd frontend; pnpm install; pnpm build

# 启动（API 和页面同一个进程）
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
```

打开 **http://127.0.0.1:8000** · 接口文档在 `/docs`

> **为什么要指定解释器**：PATH 上的 `python` 是 MSYS2 版，没有 pip。
> 直接用 `python app.py` 会报 `ModuleNotFoundError`。启动脚本会自动用 venv。

---

## 已上线

### 算法库（62 个）

| 分类 | 算法 | 引入的新能力 |
|---|---|---|
| 排序 | 冒泡 | 比较 / 交换 |
| 排序 | 选择 | `select` 事件、常亮「当前最小值」 |
| 排序 | 插入 | `write` 事件（右移，不是交换） |
| 排序 | 快速 | 递归区间 `span`、常亮基准 |
| 排序 | 归并 | 辅助数组 `aux`（第二行数据） |
| 查找 | 二分 | 「数组 + 目标值」参数模型、区间收缩 |
| 数据结构 | 栈 | **第一个非数组形态**：`StackState` + 竖向渲染器 |
| 数据结构 | 队列 | `QueueState` + 横向渲染器、`n/k` 参数面板 |
| 数据结构 | 链表 | `LinkedListState` + 节点/箭头、命名指针（prev/cur/next） |
| 数据结构 | 二叉搜索树 | `TreeState` + **中序布局**（横坐标天然有序） |
| 数据结构 | 红黑树 | 节点颜色 + 插入/删除修复：变色、旋转、NIL 哨兵 |
| 数据结构 | 堆 | 复用 `TreeState` + **层序布局** + 数组视图（树与数组同一份数据） |
| 图论 | BFS | `GraphState` + **确定性力导向布局** + 距离表 + 待处理集合 |
| 图论 | DFS | 复用 `GraphState`，仅取出顺序不同（栈 vs 队列） |
| 图论 | Dijkstra | 优先队列 + 距离松弛 + 前驱表 |
| 图论 | Prim | 生成树已选边高亮 + 总权重面板 |
| 图论 | Kruskal | 并查集（路径压缩）+ 按权重排序选边 |
| 分析 | 时间复杂度 | 双对数理论曲线 + **真实执行**的性能实验 |
| 分析 | 空间复杂度 | 额外占用分类对照（原地 / 递归栈 / 辅助数组） |
| 排序 | 堆排序 | 数组即二叉树：下标 2i+1 / 2i+2，完全原地无递归 |
| 排序 | 希尔排序 | 大间隔粗排 + 逐步缩小到 1，插入排序的加强版 |
| 排序 | 计数排序 | 不比较元素，用计数数组直接定位（线性时间） |
| 查找 | 线性查找 | 二分的对照组：不需要任何前提 |
| 图论 | 拓扑排序 | 入度归零顺序，输出序列本身即答案 |
| 图论 | Bellman-Ford | 负权边 + 反复松弛 V-1 轮 |
| 分析 | 性能对比 | 三种排序同输入横向对比，操作计数 + 耗时 |
| 数组与技巧 | 滑动窗口最大值、无重复字符的最长子串、最大子数组和 | 单调队列、滑动窗口、Kadane |
| 动态规划 | 0/1 背包、LCS、编辑距离、LIS、矩阵连乘、最长回文子串、爬楼梯、打家劫舍、零钱兑换、不同路径 | 二维 DP 表（MatrixState） |
| 字符串 | KMP、Rabin-Karp、Manacher | 文本/模式/next 表、滚动哈希、回文半径 |
| 回溯 | 全排列、N 皇后、组合总和、子集、括号生成 | 交换与撤销、棋盘回溯、组合路径 |
| 贪心 | 活动选择、霍夫曼编码 | 按结束时间排序、最小堆建树 |
| 数据结构 | 哈希表、AVL 树、Trie、线段树、树状数组、并查集、LRU 缓存 | 表格 / 树 / 节点角标 |
| 图论 | Floyd-Warshall、Tarjan SCC、最大流、A*、二分图最大匹配、岛屿数量 | 距离矩阵、DFS 栈、边流量、匹配边 |

### 操作系统（调度 + 死锁，一个入口）

进程调度**没有"正在执行的代码行"**，所以这里不复用算法的 `Step` 协议
（`code_line` 是必填字段，硬填一个常数值只会造出无意义的字段）。
改用独立的 `ScheduleState`：某一时刻的 CPU、就绪队列、时间轴快照。

| 算法 | 看点 |
|---|---|
| FCFS 先来先服务 | 一个长作业会把后面全堵住 |
| SJF 短作业优先 | 平均等待最低，但长作业可能饿死 |
| 优先级 | 数字越小越急，低优先级可能饿死 |
| RR 时间片轮转 | 每片一换，所有进程都能得到响应 |

同一组进程在四种算法下的 Gantt 时间轴并排对比，平均等待时间直接可比。

#### 进程同步 · 死锁（2 个对照演示）

两个线程各持一把锁、各等对方那把 → 等待关系成环 → 谁也无法推进。

| 演示 | 结果 |
|---|---|
| 交叉加锁（T1 拿 A 要 B，T2 拿 B 要 A） | 环形成，死锁 |
| 统一加锁顺序（两人都按 A → B 申请） | 不会成环，安全 |

**执行顺序是写死的脚本，不是真实线程调度。** 真实线程十次可能只死锁一次，
学生看到"这次没事"正好学反了——教学需要的是最坏的那个交错，所以页面上明确标注了这一点。

### 函数实验室（5 个主题 · 11 个实验）

聚焦"代码跑起来之后发生了什么"——参数怎么绑定、局部变量活多久、调用栈怎么长起来又怎么收回去。

| 实验 | 看什么 |
|---|---|
| 函数调用与返回 | 参数绑定 → 局部变量 → return |
| 多参数传递 | 多个形参同时出现在同一帧 |
| 多层函数调用 | 栈从 1 层长到 4 层再逐层收回 |

**和算法模块的关键区别**：算法需要手写 `trace.compare()` 这类埋点来表达"这是一次比较"；
函数执行只关心执行事实，所以用 **`sys.settrace`** 自动捕获——演示代码保持教科书原样。

两套记录器，共用一个播放器。

### 自定义代码区（写自己的 Python）

`/playground`：用户写任意 Python，运行后逐帧回放——代码高亮、数据图、输出三者停在同一行。
**没有解说词**：算法页的讲解是作者手写的，用户代码没人替它写，所以这里靠图自己说话。

```
data = [5, 2, 9, 1]
bubble(data)        → 舞台自动切到柱状图，交换的两根柱子当场变色
```

- **列表 → 柱状图、二维表 → 矩阵、邻接表 → 图、`left/right` 或 `children` → 树、`deque` → 队列、`set` → 集合、字符串 → 字符格、普通对象 → 属性表**
- 判定不只看值长什么样：还扫一遍源码的**操作语义**（`deque` / `append`+`pop` / `pop(0)` / `set.add`），所以"栈还是队列"不会认错
- **主舞台 + 卫星卡**：每帧并列最多 4 个候选，点卫星卡就把它升成主舞台——BFS 里图、队列、已访问集合并列可见
- **可以直接粘贴算法库的源码**：`Tracer` / `trace` 在这里是同名替身，`trace.compare / swap / pivot / focus` 翻成同样的高亮；只有函数定义没有调用时，自动拿一列数据跑一次
- 想固定画某个变量，或手动标一个位置：`show(x)` / `mark(i, kind="compare")`
- 执行在**子进程**里：步数 + 墙钟双预算、POSIX 内存上限、导入白名单、`print` 收进输出面板
- 死循环会在几百步后停住并提示，不会拖垮页面

细节与安全边界见 [docs/PLAYGROUND.md](docs/PLAYGROUND.md)。

---

## 核心设计

### 1. Step 协议：后端是唯一真相

```python
Step = {
  step: 1,                     # 1 起，连续
  event_type: "compare",       # init/compare/swap/write/select/recurse/mark_sorted/done
  code_line: 7,                # 相对源码块的 1 起行号
  description: "比较 a[0] = 5 与 a[1] = 2",
  state: { kind: "array", items: [...], span: [0, 7], aux: null },
  highlights: [{ target: "array[0]", kind: "compare" }],
  variables: { i: 0, j: 1 },
}
```

每一步都是**完整快照**，所以回退、跳转、分享某一帧都是 O(1)——不需要重放算法。

### 2. `code_line` 永远不会错位

这类 bug 最阴险：错一格页面照常渲染，只是高亮停错了行，可能几周后才发现。
所以做了五层防御（详见 [ARCHITECTURE.md §13](docs/ARCHITECTURE.md)）：

| 层 | 机制 |
|---|---|
| L0 | 算法源码里**不允许出现手写行号** |
| L1 | `sys._getframe(1).f_lineno` 从调用栈取真实行号 |
| L2 | 源码用 `inspect.getsourcelines` 取，发过去的就是跑过的那段 |
| L3 | 用 AST 定位 `def` 行，修正装饰器造成的偏移 |
| L4 | 测试断言「每个 step 指向的行确实含 tracer 调用」+ 全行覆盖率 |
| L5 | 前端越界就不高亮，绝不根据事件类型猜行号 |

### 3. 播放器与算法无关

`usePlayer` 只认识 `{ cursor, playing, speed }`，不认识任何具体算法。
自动播放靠 rAF 时钟推进游标，单步/回退/跳转都是同步改游标。

### 4. 可视化按 state 类型分发

```tsx
// features/visualization/Visualizer.tsx
switch (step.state.kind) {
  case 'array':       return <ArrayStage ... />
  case 'stack':       return <StackStage ... />
  case 'queue':       return <QueueStage ... />
  case 'linked-list': return <LinkedListStage ... />
  case 'tree':        return <TreeStage ... />
  case 'graph':       return <GraphStage ... />
  default:            return <未知形态降级提示 />   // 后端先发、前端没跟上时不白屏
}
```

新增一种数据结构形态时，只需注册一个渲染器，**页面本身不用改**。
遇到不认识的 `kind` 会降级成提示，而不是整页崩溃。

**树的坐标由前端算**（ADR-007）。后端只给拓扑和一个布局提示：

| 布局 | 用于 | 横坐标 |
|---|---|---|
| `inorder` | BST | 中序遍历序号——所以从左到右看天然是有序的 |
| `level` | 堆 | 层内槽位——和数组下标一一对应 |

---

## 架构演进证据

每加一个算法都会引入一点新东西，但核心组件始终没动：

| 新增内容 | `usePlayer` | `PlaybackBar` | `CodeView` | `AlgorithmPage` |
|---|---|---|---|---|
| 6 个排序 / 查找算法 | 0 改动 | 0 改动 | 1 次（加 `trace` 词法） | 0 改动 |
| 栈 / 队列（新形态） | 0 改动 | 0 改动 | 0 改动 | 1 次（可视化登记表 + 输入面板分发） |
| 链表 / BST / 堆（节点形态） | 0 改动 | 0 改动 | 0 改动 | **0 改动** |

协议被扩展了 6 次，**播放器一行都没改过**。第三次加形态时，页面已经不需要改了——
登记表和输入面板分发是我在接栈/队列时就多付的那份成本，现在开始回本。

---

## 测试

```powershell
cd backend;  .\.venv\Scripts\python.exe -m pytest   # 4846 项
cd frontend; node scripts/e2e.mjs                   # 231 项端到端
             node scripts/audit.mjs                 # 296 项视觉审计
```

| 套件 | 覆盖 |
|---|---|
| **pytest 4846** | I1–I8 协议不变量（对每个算法参数化）、行号完整性、算法性格、API 错误形状、SPA 托管、自定义代码区的死循环/越权/推断、62 个算法结果 |
| **e2e 231** | 播放/暂停/单步/回退、代码行同步、自定义输入与校验、命令面板、深链接、双主题、编辑器两层对齐、卫星卡升降、红黑树/DP/字符串/AVL/最大流渲染、手机端导航菜单、图论专题筛选 |
| **audit 296** | 64 个页面 × 4 档宽度无横向溢出、双主题对比度（WCAG AA）、复杂度图结构、编辑器光标对齐、图的越界与边长、卫星卡不撑破左栏 |

---

## 工程结构

```
frontend/src/
  features/{algorithms,code,player,steps,theme,search,visualization,functions,playground}
  components/{ui,layout}
  pages/
backend/app/
  algorithms/{sorting,searching}   ← 真实实现 + 步骤记录
  playground/                      ← 用户代码：子进程执行 + 值→图推断
  schemas/step.py                  ← 前后端唯一契约
  services/executor.py
  api/routes/
docs/                              ← PRD / 架构 / 设计系统 / 路线图 / 部署 / 自定义代码区
```

**约束**：`features/` 之间不直接 import，只通过 `types/` 与 `services/`。

---

## 文档

- [PRD](docs/PRD.md) — 定位、用户、信息架构、功能分级
- [ARCHITECTURE](docs/ARCHITECTURE.md) — 10 条 ADR、Step 协议、行号五层防御
- [PLAYGROUND](docs/PLAYGROUND.md) — 自定义代码区：执行模型、值→图推断、安全边界
- [DESIGN_SYSTEM](docs/DESIGN_SYSTEM.md) — 双主题 token、字阶、组件规范、反模式
- [ROADMAP](docs/ROADMAP.md) — 阶段门禁与进度
- [DEPLOY](docs/DEPLOY.md) — 单进程 / 前后端分离 / 容器

---

## 演示用的四个交互

| 交互 | 怎么用 | 为什么值得讲 |
|---|---|---|
| **点代码行跳转** | 点代码面板任意一行，跳到该行首次执行的那一步 | 只有 code_line 精确才成立——别的可视化站做不到 |
| **URL 带步骤号** | ?items=...&step=12 打开就停在第 13 步 | 可以把"看这一步"直接发给别人 |
| **最坏情况引导** | 快排页点「换成已有序数组」 | 步数 38 → 51，当场看到 O(n²) 退化 |
| **步骤筛选** | 全部 / 关键步 / 只看交换（插入排序是"只看写入"） | 冒泡 48 步压到 15 步，节奏立刻紧凑 |

筛选只改变"看哪些帧"，不改变帧本身——每一帧仍是完整快照，代码行与状态依然一一对应。

## 三个已知取舍

**1. 代码面板展示了 `trace.*` 调用。**
因为高亮必须指向真正执行的那一行。去掉它需要 AST 改写（注入追踪调用 + 维护行号映射），是独立的一块工作。
现在的处理是把它染成灰色、悬挂缩进处理折行，读起来仍清爽。

**2. 复杂度图纵轴取对数。**
否则 `O(n²)` 会把其它四条压扁到底边。图上有标注说明。

**3. 自定义代码区不是真沙箱。**
子进程 + 超时 + 内存上限 + 导入白名单挡住了死循环、内存炸弹和顺手 `import os`，
但挡不住铁了心要逃的人（反射拿 `os` 这类）。公开部署靠并发 2 + 每 IP 每分钟 20 次兜底；
真要做到"什么代码都敢跑"，得换成每次执行一个一次性容器。
