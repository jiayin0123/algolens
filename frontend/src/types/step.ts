/**
 * 前后端共享的步骤协议（前端镜像）。
 * 字段名与 backend/app/schemas/step.py 一一对应，改这里必须同步改那里。
 */

export type EventType =
  | 'init'
  | 'compare'
  | 'swap'
  | 'write'
  | 'mark_sorted'
  | 'select'
  | 'recurse'
  | 'push'
  | 'pop'
  | 'enqueue'
  | 'dequeue'
  | 'peek'
  | 'visit'
  | 'relax'
  /** 只表示"执行到了这一行"，没有更强的语义（自定义代码区用） */
  | 'line'
  | 'done'

export type HighlightKind =
  | 'active'
  | 'compare'
  | 'swap'
  | 'pivot'
  | 'sorted'
  | 'muted'
  | 'path'

export type Cell = number | string | boolean

export interface ArrayState {
  kind: 'array'
  items: Cell[]
  /** 当前处理区间（闭区间），用于递归类算法 */
  span?: [number, number] | null
  /** 辅助数组，归并排序的暂存区 */
  aux?: Cell[] | null
}

export interface StackState {
  kind: 'stack'
  items: Cell[]
  /** 栈顶下标；空栈是 -1 */
  top: number
}

export interface QueueState {
  kind: 'queue'
  items: Cell[]
  head: number
}

export interface ListNode {
  id: string
  value: Cell
  next: string | null
}

export interface LinkedListState {
  kind: 'linked-list'
  nodes: ListNode[]
  head: string | null
  /** 命名指针，例如 { prev: 'n1', cur: 'n2' } */
  pointers: Record<string, string>
}

export interface TreeNode {
  id: string
  value: Cell
  left: string | null
  right: string | null
  /** N 叉树用 children；二叉树留空。前端取并集。 */
  children?: string[] | null
  /** 红黑树节点颜色；普通二叉树 / 堆为空 */
  color?: 'red' | 'black' | null
  /** 节点角标：AVL 平衡因子、线段树区间、Trie 终止标记等 */
  badge?: string | null
}

export interface TreeState {
  kind: 'tree'
  nodes: TreeNode[]
  root: string | null
  /** inorder：按中序排横坐标（BST）；level：按层序排（堆） */
  layout: 'inorder' | 'level'
  /** 堆额外提供的数组视图 */
  array: Cell[] | null
}

export interface MatrixState {
  kind: 'matrix'
  rows: Cell[][]
  /** 行/列表头；null 表示没有表头 */
  row_labels?: (string | null)[] | null
  col_labels?: (string | null)[] | null
  /** 超出展示上限（后端截断时置位） */
  truncated: boolean
}

export interface SetState {
  kind: 'set'
  items: Cell[]
  truncated: boolean
}

export interface TextState {
  kind: 'text'
  chars: string[]
  truncated: boolean
}

export type State =
  | ArrayState
  | StackState
  | QueueState
  | LinkedListState
  | TreeState
  | GraphState
  | MatrixState
  | SetState
  | TextState

export interface GraphNode {
  id: string
  label: string
}

export interface GraphEdge {
  source: string
  target: string
  weight: number | null
  /** 最大流算法用：当前流量；其它图算法为空 */
  flow?: number | null
}

export interface GraphState {
  kind: 'graph'
  nodes: GraphNode[]
  edges: GraphEdge[]
  directed: boolean
  /** unvisited / frontier / visited / current */
  status: Record<string, string>
  /** BFS 里是层数，Dijkstra 里是最短距离 */
  distances: Record<string, number | null>
  parents: Record<string, string | null>
  /** 当前待处理集合（队列 / 栈 / 优先队列） */
  frontier: string[]
  /** 已确定的最短路径节点序列 */
  path: string[]
  /** 最小生成树已选中的边，形如 "A-B"；Prim / Kruskal 用 */
  tree: string[]
}

export interface Highlight {
  /** 语义地址，如 "array[3]"；不传数字下标以便跨形态复用 */
  target: string
  kind: HighlightKind
}

export interface Step {
  /** 1 起，连续递增 */
  step: number
  event_type: EventType
  /** 相对 code.lines 的 1 起行号 */
  code_line: number
  description: string
  state: State
  highlights: Highlight[]
  variables: Record<string, Cell | null>
}

export interface CodeBlock {
  language: 'python'
  lines: string[]
}

export interface RunResult {
  slug: string
  filename: string
  code: CodeBlock
  steps: Step[]
  result: { items: Cell[] }
  total_steps: number
  truncated: boolean
  duration_ms: number
}

export const EVENT_LABEL: Record<EventType, string> = {
  init: '初始化',
  compare: '比较',
  swap: '交换',
  write: '写入',
  mark_sorted: '就位',
  select: '选定',
  recurse: '递归',
  push: '入栈',
  pop: '出栈',
  enqueue: '入队',
  dequeue: '出队',
  peek: '查看',
  visit: '访问',
  relax: '松弛',
  line: '执行',
  done: '完成',
}

/** 变量值的展示格式：布尔按 Python 的 True/False 显示，空值显示破折号 */
export function formatCell(value: Cell | null): string {
  if (value === null) return '—'
  if (typeof value === 'boolean') return value ? 'True' : 'False'
  return String(value)
}

/** 从 highlights 里取出某个 kind 的全部下标（支持 array / aux / stack / queue） */
export function indicesOf(
  step: Step,
  kind: HighlightKind,
  target: 'array' | 'aux' | 'stack' | 'queue' = 'array',
): number[] {
  const prefix = `${target}[`
  return step.highlights
    .filter((h) => h.kind === kind && h.target.startsWith(prefix))
    .map((h) => Number(h.target.slice(prefix.length, -1)))
    .filter((index) => Number.isInteger(index) && index >= 0)
}

/** 该位置是否被某种高亮覆盖（不关心具体是第几个） */
export function hasHighlight(step: Step, kind: HighlightKind, target: string): boolean {
  return step.highlights.some((h) => h.kind === kind && h.target === target)
}
