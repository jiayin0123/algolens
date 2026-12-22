"""步骤协议——前后端唯一契约。

前端镜像在 frontend/src/types/step.ts，字段改动必须两边同步。
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field

# bool 必须排在 int 前面：JSON 的 true 在宽松联合里会被吞成 1
Cell: TypeAlias = bool | int | float | str


class EventType(str, Enum):
    INIT = "init"
    COMPARE = "compare"
    SWAP = "swap"
    WRITE = "write"
    MARK_SORTED = "mark_sorted"
    # 选中某个位置作为"当前最优/基准"（选择排序的最小值、快排的 pivot）
    SELECT = "select"
    RECURSE = "recurse"
    # 线性结构
    PUSH = "push"
    POP = "pop"
    ENQUEUE = "enqueue"
    DEQUEUE = "dequeue"
    PEEK = "peek"
    # 图论
    VISIT = "visit"
    RELAX = "relax"
    # 通用：只表示"执行到了这一行"，没有更强的语义（自定义代码区用）
    LINE = "line"
    DONE = "done"


class HighlightKind(str, Enum):
    ACTIVE = "active"
    COMPARE = "compare"
    SWAP = "swap"
    PIVOT = "pivot"
    SORTED = "sorted"
    MUTED = "muted"
    """图论专用：已经确定的最短路径"""
    PATH = "path"


class Highlight(BaseModel):
    """target 用语义地址，不用裸数字，方便将来扩展到 stack / node / edge。"""

    target: str = Field(min_length=1)
    kind: HighlightKind


class ArrayState(BaseModel):
    kind: Literal["array"] = "array"
    items: list[Cell]
    span: tuple[int, int] | None = Field(
        default=None, description="当前处理区间，闭区间；用于递归类算法"
    )
    aux: list[Cell] | None = Field(
        default=None, description="辅助数组；归并排序用它展示暂存区"
    )


class StackState(BaseModel):
    kind: Literal["stack"] = "stack"
    items: list[Cell]
    """栈顶下标；空栈是 -1"""
    top: int = -1


class QueueState(BaseModel):
    kind: Literal["queue"] = "queue"
    items: list[Cell]
    """队首下标；队列语义上从 0 开始"""
    head: int = 0


class ListNode(BaseModel):
    id: str
    value: Cell
    next: str | None = None


class LinkedListState(BaseModel):
    kind: Literal["linked-list"] = "linked-list"
    nodes: list[ListNode]
    head: str | None = None
    """命名指针，例如 {"prev": "n1", "cur": "n2"}；由前端画成标签"""
    pointers: dict[str, str] = Field(default_factory=dict)


class TreeNode(BaseModel):
    id: str
    value: Cell
    left: str | None = None
    right: str | None = None
    """N 叉树用 children；二叉树留空。两者可以同时存在，前端取并集。"""
    children: list[str] | None = None
    """红黑树节点颜色；普通二叉树 / 堆留空。"""
    color: Literal["red", "black"] | None = None
    """节点角标：AVL 的平衡因子、线段树的区间、Trie 的终止标记等。"""
    badge: str | None = None


class TreeState(BaseModel):
    kind: Literal["tree"] = "tree"
    nodes: list[TreeNode]
    root: str | None = None
    # 坐标由前端算（ADR-007），这里只给拓扑和一个布局提示
    """inorder：按中序排横坐标（BST 用，画出来天然有序）
    level：按层序排（堆用，和数组下标一一对应）"""
    layout: Literal["inorder", "level"] = "inorder"
    """堆额外用数组视图，展示 i ↔ 2i+1 / 2i+2 的对应关系"""
    array: list[Cell] | None = None


class GraphNode(BaseModel):
    id: str
    label: str


class GraphEdge(BaseModel):
    source: str
    target: str
    weight: float | None = None
    """最大流算法用：这条边当前已经流过的流量。其它图算法留空。"""
    flow: float | None = None


class GraphState(BaseModel):
    kind: Literal["graph"] = "graph"
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    directed: bool = False
    """每个节点的访问状态：unvisited / frontier / visited / current
    current 是"此刻正在处理的"，frontier 是"已发现待处理"的"""
    status: dict[str, str] = Field(default_factory=dict)
    """距离表（BFS 里是层数，Dijkstra 里是最短距离）。
    值可能是 None（还没到达）或 float('inf')（不可达）。"""
    distances: dict[str, float | None] = Field(default_factory=dict)
    """前驱，用于回溯最短路径"""
    parents: dict[str, str | None] = Field(default_factory=dict)
    """当前待处理集合（BFS/DFS 的队列或栈、Dijkstra 的优先队列），按顺序展示"""
    frontier: list[str] = Field(default_factory=list)
    """已经确定的路径（节点序列），用于高亮整条路线"""
    path: list[str] = Field(default_factory=list)
    """最小生成树已选中的边，形如 "A-B"；Prim / Kruskal 用"""
    tree: list[str] = Field(default_factory=list)


class MatrixState(BaseModel):
    """二维表格。

    自定义代码区里最常见的两种东西都落在这里：DP 的 dp[i][j]、
    以及 dict[str, 数值] 这种"计数表"。行列表头是可选的。
    """

    kind: Literal["matrix"] = "matrix"
    rows: list[list[Cell]]
    row_labels: list[str | None] | None = None
    col_labels: list[str | None] | None = None
    """超出展示上限时前端显示"还有 N 行/列"的提示"""
    truncated: bool = False


class SetState(BaseModel):
    """集合：没有顺序，所以不画下标，画成一组标签。"""

    kind: Literal["set"] = "set"
    items: list[Cell]
    truncated: bool = False


class TextState(BaseModel):
    """字符串：按字符格画，配合下标才看得出"第几个字符"。

    为什么不做成 ArrayState：柱状图对字符毫无意义，
    而且字符的长度信息（就一个字符宽）会丢失。
    """

    kind: Literal["text"] = "text"
    chars: list[str]
    truncated: bool = False


# 判别联合：新增形态时在这里加成员，前端按 kind 分发渲染器
State: TypeAlias = Annotated[
    ArrayState
    | StackState
    | QueueState
    | LinkedListState
    | TreeState
    | GraphState
    | MatrixState
    | SetState
    | TextState,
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


def array_highlights(indices: "list[int] | range", kind: HighlightKind) -> list[Highlight]:
    return [Highlight(target=f"array[{index}]", kind=kind) for index in indices]
