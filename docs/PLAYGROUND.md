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
  limits.acquire(ip)          并发 2 / 每 IP 每分钟 20 次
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
| 滥用 | 并发 2 + 每 IP 每分钟 20 次 |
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
    viz: State | None  # 复用算法的 State 判别联合（含新增的 matrix）
    viz_name           # viz 是从哪个变量推出来的
    highlights         # mark() + 自动差分
    output             # 到这一步为止的全部输出（完整快照，回退 O(1)）
    changed
```

和 `FunctionStep` **刻意分开**：字段集合已经不同，强行合并会让函数实验室背一堆 null。

`event` 不是算法页那套语义事件（`compare` / `swap`），这里只有执行事实——
用户代码没有埋点，硬编语义就是编造。

---

## 5. 值 → 图：自动推断

`backend/app/playground/values.py`，每一步重新推断（`pick()`）。

| 值 | 形态 | 判定 |
|---|---|---|
| `[1, 2, 3]` | array | 全是标量的 list/tuple，非空 |
| `[[0, 1], [2, 3]]` | matrix | 每行都是标量序列 |
| `{"A": ["B"], "B": []}` | graph | 2 个以上键，值都是序列/映射 |
| `[("A", "B"), ("B", "C")]` | graph | 元素是长度 ≥ 2 的序列 |
| `{"a": 1, "b": 2}` | matrix（键/值两列） | 值全是标量 |
| `Node(left=…, right=…)` | tree | 有 `left` / `right` 属性 |
| `Node(value=…, next=…)` | linked-list | 有 `next` + 值字段 |
| 其它 | `None` | 前端退回调用栈 |

**优先级**：`array > matrix > graph > tree > linked-list`（数组是课程作业里最常见的主角）。

**两条稳定性规则**（不然画面会像出 bug）：

1. 上一步选中的变量名还在，就继续画它；
2. 它没了，就优先换一个**同形态**的变量，而不是跳到另一种图。

**自动高亮**：和上一步的同一张图做差分——两格互换标 `swap`，其它变化标 `active`（写入）。
`compare`（"这一步在比较"）推断不出来，要用户自己 `mark()`。

---

## 6. 用户可见的 API（注入到 `__builtins__` 同级命名空间）

```python
show(x)                      # 钉住这个值：之后每帧都画它
show(x, name="dp")           # 顺便给它起个名字（显示在图标题上）
show(x, as_="matrix")        # 强制形态，不信推断器
mark(0, kind="compare")      # 给当前这一帧的第 0 格加语义高亮
```

- `show` 存的是**对象引用**，所以原地修改（`a[i] = …`）每帧都能看到；
  如果整个重新绑定（`a = sorted(a)`），要再 `show(a)` 一次。
- `mark` 的 kind 只接受 `HighlightKind` 里的值，写错立刻抛 `ValueError`。

---

## 7. 前端结构（没有新造轮子）

| 复用 | 位置 |
|---|---|
| 播放器 / 播放条 / 键盘 | `features/player/usePlayer.ts`、`PlaybackBar.tsx` |
| 图分发 | `features/visualization/Visualizer.tsx`（新增 matrix 一个 case） |
| 数组 / 图 / 树 / 链表渲染 | 原样复用；树阶段新增可选 `title` / `hint`（用户对象不是 BST） |
| 帧卡片 | 从 `CallStackStage` 抽出 `FrameStack`，函数页和这里共用 |
| 语法着色 | `features/code/tokenizePython.ts` |

| 新写 | 位置 |
|---|---|
| 可编辑代码面板（透明 textarea 盖高亮层） | `features/playground/CodeEditor.tsx` |
| 舞台包装（有图 → Visualizer，无图 → 调用栈） | `features/playground/PlaygroundStage.tsx` |
| 矩阵渲染 | `features/visualization/MatrixStage.tsx` |
| 执行 hook | `features/playground/usePlayground.ts` |
| 页面 | `pages/PlaygroundPage.tsx` |

**编辑器的两难**：不引 Monaco（一个 chunk ~1MB），所以用"两层叠在一起"——
底下是只读的语法色层（也是高度基准），上面盖一个文字透明、只留光标的 textarea。
两层必须严格同字号、同行高、同内边距、同换行规则，否则光标会跑偏；
`e2e.mjs` 里用"点击第 3 行 → 光标落在第 3 行"和"两层高度一致"两条断言守住。

**图上还有两个容易踩的坑**：

1. SVG 的 `max-height: 100%` 在父容器高度不确定（只有 max-height）时会被浏览器
   直接忽略，图会比卡片高，被 `overflow-hidden` 从顶部裁掉——节点正好在最上面就
   "看不见了"。所以自定义代码区传 `maxWidth/maxHeight`，由 JS 算死宽高
   （算法页不传，保持原来的撑满行为）。
2. 舞台比算法页窄，同样的尺寸画出来边会拉得很长，所以这里把图限在 600×360。
   审计里加了三条不变量：节点不越出卡片、图不撑满舞台宽度、边长 ≤ 卡片宽的 1/3。

---

## 8. 已知边界

- 只有 `print` 的输出，没有 `input()`（会 `EOFError`）。
- 不支持多文件 / 相对导入。
- 一次执行的帧是完整快照，payload 会涨：400 步的排序约 35KB，
  深递归（50 层）约 290KB。上限 2000 步时最坏几 MB，gzip 后仍在可接受范围。
- 自动推断可能选错主角（比如 BFS 里同时有 `adj`、`seen`、`queue`）。
  这是设计上的取舍：宁可给一个能看的图 + 允许 `show()` 覆盖，也不做"猜用户意图"。
