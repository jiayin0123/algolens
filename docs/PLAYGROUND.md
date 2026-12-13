# 自定义代码区（Playground）

> 状态：已上线 · 入口 `/playground`

用户写自己的 Python，点运行，得到**逐帧快照**：代码高亮、数据图、输出三者始终停在同一行。
这里**没有事先写好的解说词**——算法页的 `description` 是作者手写的，用户代码没人替它写，
所以这一步发生什么必须由"图 + 行高亮 + 变量值"自己说清楚。

---

## 1. 它是什么，不是什么

**是**：一个把"执行过程"变成可回放帧的编译区。`compile()` → 逐行执行 → 每一步记一帧。

**不是**：

- 不是真沙箱。子进程 + 超时 + 内存上限 + 导入白名单挡住误伤和淘气，
  挡不住铁了心要逃的人（`().__class__.__base__.__subclasses__()` 这类）。
  公开部署时靠限流兜底，见 §3。
- 不是通用 IDE。没有补全、没有 lint、没有多文件、没有 stdin。
- 不画推断不出来的东西。认不出的值返回 `None`，前端降级成调用栈视图，
  **不画一张似是而非的图**。

---

## 2. 执行模型

```
POST /api/v1/playground/run
        │
        ▼
  limits.acquire(ip)          并发 2 / 每 IP 每分钟 60 次（可配）
        │
        ▼
  subprocess.run(python -m app.playground.child)      timeout = ms + 1.5s
        │   stdin: {code, max_steps, timeout_ms}
        │   env:   只留跑 Python 必需的环境变量（ALGOLENS_/RENDER_/SECRET 全部剔除）
        │   POSIX: RLIMIT_AS = 320MB（Windows 没有 resource，跳过）
        ▼
  child: compile → sys.settrace → exec
        │   步数用尽 / 墙钟到点 → 抛 _Abort（BaseException 子类，用户的 except 拦不住）
        │   print → 重定向进缓冲区（绝不落到服务器日志）
        ▼
  stdout: JSON（steps[] + error + output），父进程用 Pydantic 校验后才发出去
```

**为什么必须是子进程**：`sys.settrace` 拦不住 C 层的阻塞（`time.sleep(100)`、
`sum(range(10**9))`）；`RLIMIT_AS` 只能设在子进程上；用户代码把解释器搞崩时，
死的应该是子进程。代价是每次 +80ms 进程启动——对这个交互可以接受。

**为什么中断用 `BaseException`**：`except Exception` 是用户代码里最常见的写法，
用它做中断信号会被吞掉，执行就停不下来了。

| 约束 | 值 | 触发后的表现 |
|---|---|---|
| 步数 | 默认 400，上限 2000 | `truncated=true`，前端提示"步数用尽" |
| 墙钟 | 默认 4s | `error.type = "Timeout"` |
| 调用深度 | 50 层 | `error.type = "RecursionError"` |
| 内存（POSIX） | 320MB | `MemoryError` 变成一步 error |
| 输出 | 200 行 × 240 字 | 超出丢弃，计数仍保留 |

---

## 3. 安全边界（诚实版）

| 有防护 | 方式 |
|---|---|
| 卡死 | 步数预算（解释器内部触发）+ 父子两级超时 |
| 吃内存 | POSIX `RLIMIT_AS`；Windows 只有超时 |
| 越权文件 / 网络 | 白名单 `__import__`；`open` / `eval` / `exec` / `input` 不在 `__builtins__` 里 |
| 滥用 | 并发 2 + 每 IP 每分钟 60 次（`ALGOLENS_PLAYGROUND_RPM` 可调） |
| 环境泄漏 | 子进程环境变量按前缀剔除（`ALGOLENS_` / `RENDER_` / `DATABASE_` / `AWS_` / `SECRET` / `TOKEN`） |

**没有防护**：通过反射拿 `os`、CPU 侧信道、把输出当信道往外传。
这是课程项目；真要公网长期开放，需要换容器级隔离（每次执行一个一次性容器）。

---

## 4. 步骤协议

`backend/app/schemas/playground.py` ↔ `frontend/src/types/playground.ts`

```python
PlaygroundStep:
    step, event(call|line|return|done|error), code_line, frame_id
    description        # 自动生成："第 3 行：a[j], a[j + 1] = ..."
    frames             # 复用函数实验室的 Frame（id / function / line / locals / returned）
    globals
    viz: State | None  # 主舞台（= views[0].state），复用算法的 State 判别联合
    viz_name           # 主舞台来自哪个变量
    views              # 全部候选，最多 4 个；role = main / extra
    highlights         # mark() + 自动差分
    output             # 到这一步为止的全部输出（完整快照，回退 O(1)）
    changed
```

和 `FunctionStep` **刻意分开**：字段集合已经不同，强行合并会让函数实验室背一堆 null。

`event` 不是算法页那套语义事件（`compare` / `swap`），这里只有执行事实——
用户代码没有埋点，硬编语义就是编造。

---

## 5. 值 → 图：三层判定

只看值的形状必然出错：`[1, 2, 3]` 可能是数组、栈、队列、集合，长得一模一样。
真正区分它们的是**操作**。所以判定分三层，从上往下优先：

| 层 | 证据 | 例子 |
|---|---|---|
| **L1 显式** | 用户调用 | `show(x, as_="matrix")`、`mark(i, kind="compare")` |
| **L2 静态**（`hints.py`，扫一遍 AST） | `q = deque()`；`x.append` + `x.pop()`；`x.pop(0)`；`x.add`；`node.children`；`dp[i][j] =`；类型注解 `list[int]` | 栈 / 队列 / 集合 / 树 / 二维表 |
| **L3 动态**（`values.py`，看运行时的值） | 运行时类型 + 形状 | 数组 / 矩阵 / 图 / 树 / 链表 / 对象属性表 |

`hint` 只改形态、不改排序——被 `append` 过的列表不会因此盖过真正的图，
否则 BFS 里 `queue` 会把 `adj` 挤下主舞台。

| 你写的 | 舞台画成 | 靠哪一层 |
|---|---|---|
| `[1, 2, 3]` | 柱状图 | L3 |
| `[[0]*3 for _ in range(2)]` | 矩阵 | L3（字面量也能被 L2 认出来） |
| `{"A": ["B"], "B": []}` | 图 | L3 |
| `{"val": 1, "children": [...]}` | 树 | L3（字典当节点） |
| `Node(left=…, right=…)` | 二叉树 | L3 |
| `Node(children=[…])` | N 叉树 | L3 |
| `Node(value=…, next=…)` | 链表 | L3 |
| `deque([...])` | 队列 | L3（类型）/ L2 |
| `xs.append(x); xs.pop()` | 栈 | **L2** |
| `q.append(x); q.pop(0)` | 队列 | **L2** |
| `set()` / `{1, 2}` | 集合（chips） | L3（类型） |
| `"algo"` | 字符格 + 下标 | L3（类型） |
| 普通类实例 | 属性表（`属性 / 值`） | L3（`vars()`） |
| 认不出来 | `None` | 前端退回调用栈 |

**自动高亮**：和上一步的同一张图做差分——两格互换标 `swap`，其它变化标 `active`（写入）。
`compare`（"这一步在比较"）推断不出来，要用户自己 `mark()`。

---

## 6. 多视图：主舞台 + 卫星卡

每帧不只挑一个变量，而是**并列最多 4 个**（`PlaygroundView`）。
第一个是主舞台，其余最多 3 张卫星卡渲染在舞台下方；点任意一张，
它就升成主舞台（纯前端重排，不用重跑），点「正在看 x ↺」还原。

为什么：`queue`、`seen`、`obj` 在"只挑一个"的规则下永远输给 `adj`，
BFS 的一半数据就消失了。并列之后 **总有东西可看**，歧义交给用户。
`show()` 从"必须会的开关"退化成"我想固定看这个"的高级用法。

排序规则：

1. 上一步的主舞台变量还在 → 继续当主舞台（粘性，防止画面跳）；
2. 否则按形态优先级：`array > matrix > graph > tree > linked-list > queue > stack > set > text`；
3. 同分按变量名排，保证同一份代码每次跑出来的图一样；
4. 同一个对象被两个名字引用时只画一次；
5. `text` 只在没有别的结构时才出现（避免"当前元素是字符串"占一张卡）。

---

## 7. 用户可见的 API（注入到 `__builtins__` 同级命名空间）

```python
show(x)                      # 钉住这个值：之后每帧都画它
show(x, name="dp")           # 顺便给它起个名字（显示在图标题上）
show(x, as_="matrix")        # 强制形态，不信推断器
mark(0, kind="compare")      # 给当前这一帧的第 0 格加语义高亮
```

- `show` 存的是**对象引用**，所以原地修改（`a[i] = …`）每帧都能看到；
  如果整个重新绑定（`a = sorted(a)`），要再 `show(a)` 一次。
- `mark` 的 kind 只接受 `HighlightKind` 里的值，写错立刻抛 `ValueError`。

### 7.1 粘贴算法库的源码也能跑

最容易拿到的"可改代码"就是算法页那段源码，而它是带埋点的。所以这里注入了一个同名的
`Tracer`（`playground/tracer.py`）：

```python
def quick_sort(items: list[int], trace: Tracer):   # ← Tracer 在这里有定义
    ...
    trace.compare(j, hi, i=i, j=j)                 # ← 翻译成"比较"高亮
    trace.focus(lo, hi)                            # ← 翻译成数组处理区间
```

| `trace.*` | 效果 |
|---|---|
| `compare` / `compare_key` / `probe` | `compare` 高亮 |
| `swap` | `swap` 高亮 |
| `pivot` / `select` | `pivot` 高亮 |
| `write` / `place` / `shift` / `copied` | `active`（写入）高亮 |
| `mark` / `done` / `found` | `sorted` 高亮 |
| `focus(lo, hi)` | 数组的 `span` 区间 |
| 其它不认识的方法 | 当"没点名"处理，**不抛异常**（粘贴的代码不该因为多调一个方法就整段跑不起来） |

高亮是"下一步生效"的：`trace.compare(...)` 在行事件之后才执行，所以它记录的动作
挂到紧随其后的那一帧上。

**没有调用语句时自动调用**：粘贴过来的通常只有 `def`，没有 `quick_sort(data, Tracer())`。
执行完如果一行都没跑过用户函数，就找一个"看起来是入口"的函数——第一个参数叫
`items` / `arr` / `array` / `data` / `xs` / `nums` / `values`，最多再带一个 `trace`——
用 `[5, 2, 9, 1, 5, 6]` 调一次，并把这一列数据绑到同名模块变量上（否则函数返回后舞台上就空了）。
响应里的 `auto_call` 字段会写明调用了什么，前端在舞台下方显示。

规则是"只认保守的命名"，`def helper(x)` 不会被误调。

---

## 8. 前端结构（没有新造轮子）

| 复用 | 位置 |
|---|---|
| 播放器 / 播放条 / 键盘 | `features/player/usePlayer.ts`、`PlaybackBar.tsx` |
| 图分发 | `features/visualization/Visualizer.tsx`（新增 matrix / set / text 三个 case） |
| 数组 / 图 / 树 / 链表 / 栈 / 队列渲染 | 原样复用；树阶段新增可选 `title` / `hint`（用户对象不是 BST），并支持 N 叉 |
| 帧卡片 | 从 `CallStackStage` 抽出 `FrameStack`，函数页和这里共用 |
| 语法着色 | `features/code/tokenizePython.ts` |

| 新写 | 位置 |
|---|---|
| 可编辑代码面板（透明 textarea 盖高亮层） | `features/playground/CodeEditor.tsx` |
| 舞台包装（有图 → Visualizer，无图 → 调用栈） | `features/playground/PlaygroundStage.tsx` |
| 卫星卡（并列候选 + 点击提升） | `features/playground/SatelliteCard.tsx` |
| 矩阵 / 集合 / 字符串渲染 | `features/visualization/{MatrixStage,SetStage,TextStage}.tsx` |
| 执行 hook | `features/playground/usePlayground.ts` |
| 页面 | `pages/PlaygroundPage.tsx` |

**编辑器的两难**：不引 Monaco（一个 chunk ~1MB），所以用"两层叠在一起"——
底下是只读的语法色层（也是高度基准），上面盖一个文字透明、只留光标的 textarea。
两层必须严格同字号、同行高、同内边距、同换行规则，否则光标会跑偏；
`e2e.mjs` 里用"点击第 3 行 → 光标落在第 3 行"和"两层高度一致"两条断言守住。

**舞台上的"这次没跑成"提示**：改了代码没运行、或者这次运行失败（限流 / 超时 / 后端不可用）时，
屏幕上还是上一次的帧。不提示的话用户会以为"我改成二叉树了，图怎么还是冒泡"。
所以页面会比较「编辑器里的代码」和「生成当前帧的那份代码」，对不上就在舞台上压一条提示条
（`data-run-state`）并把舞台压暗，条上直接给"重新执行"。运行失败时提示条换成红色并写明原因。
限流默认 60 次/分（`ALGOLENS_PLAYGROUND_RPM` 可调）——一个人反复改代码试运行不该被自己卡住。

**图上还有两个容易踩的坑**：

1. SVG 的 `max-height: 100%` 在父容器高度不确定（只有 max-height）时会被浏览器
   直接忽略，图会比卡片高，被 `overflow-hidden` 从顶部裁掉——节点正好在最上面就
   "看不见了"。所以自定义代码区传 `maxWidth/maxHeight`，由 JS 算死宽高
   （算法页不传，保持原来的撑满行为）。
2. 舞台比算法页窄，同样的尺寸画出来边会拉得很长，所以这里把图限在 600×360。
   审计里加了三条不变量：节点不越出卡片、图不撑满舞台宽度、边长 ≤ 卡片宽的 1/3。

---

## 9. 已知边界

- 只有 `print` 的输出，没有 `input()`（会 `EOFError`）。
- 不支持多文件 / 相对导入。
- 一次执行的帧是完整快照，payload 会涨：400 步的排序约 35KB，
  深递归（50 层）约 290KB。上限 2000 步时最坏几 MB，gzip 后仍在可接受范围。
- 自动推断可能选错主角。这是设计上的取舍：主舞台 + 卫星卡并列 + `show()` 覆盖，
  而不是"猜得更准"。
- **对象之间的引用关系不画**：`a.child = b` 里普通对象只显示属性表，
  不画成引用图（要新渲染器，见 ROADMAP）。
- 集合里的元素不排序语义，画成 chips；`dict` 的键顺序按插入顺序截断。
