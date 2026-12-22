export interface AlgorithmExtension {
  kind: 'function' | 'process'
  to: string
  label: string
  hint: string
}

const RECURSION: AlgorithmExtension = {
  kind: 'function',
  to: '/functions/factorial',
  label: '看递归调用栈',
  hint: '函数实验室 · 每次调用都会入栈，返回时再出栈',
}

const REFERENCE: AlgorithmExtension = {
  kind: 'function',
  to: '/functions/reference-mutable',
  label: '看对象引用',
  hint: '函数实验室 · 列表传进函数后为什么会被原地修改',
}

const CALL_STACK: AlgorithmExtension = {
  kind: 'function',
  to: '/functions/call-stack',
  label: '看函数调用栈',
  hint: '函数实验室 · 函数调用与返回时，栈帧怎么变化',
}

const ROUND_ROBIN: AlgorithmExtension = {
  kind: 'process',
  to: '/scheduling/rr',
  label: '看时间片轮转',
  hint: '进程管理 · 就绪队列每次取队首，用完时间片再放回去',
}

const PRIORITY: AlgorithmExtension = {
  kind: 'process',
  to: '/scheduling/priority',
  label: '看优先级调度',
  hint: '进程管理 · 每次取优先级最高的进程',
}

const SJF: AlgorithmExtension = {
  kind: 'process',
  to: '/scheduling/sjf',
  label: '看短作业优先',
  hint: '进程管理 · 和活动选择一样，每一步都做局部最优选择',
}

const DEADLOCK: AlgorithmExtension = {
  kind: 'process',
  to: '/deadlock',
  label: '看资源竞争与死锁',
  hint: '进程管理 · 等待关系成环之后，谁也无法推进',
}

export const ALGORITHM_EXTENSIONS: Record<string, AlgorithmExtension[]> = {
  'bubble-sort': [REFERENCE],
  'selection-sort': [REFERENCE],
  'insertion-sort': [REFERENCE],
  'merge-sort': [RECURSION],
  'quick-sort': [RECURSION, REFERENCE],
  'heap-sort': [REFERENCE],
  stack: [CALL_STACK],
  'linked-list': [REFERENCE],
  queue: [ROUND_ROBIN],
  heap: [PRIORITY],
  dfs: [RECURSION],
  'activity-selection': [SJF],
  huffman: [RECURSION],
  permutations: [RECURSION, REFERENCE],
  'combination-sum': [RECURSION],
  'n-queens': [RECURSION],
  'avl-tree': [RECURSION],
  'segment-tree': [RECURSION],
  subsets: [RECURSION, REFERENCE],
  'generate-parentheses': [RECURSION],
  'tarjan-scc': [RECURSION, DEADLOCK],
}

export const extensionsFor = (slug: string) => ALGORITHM_EXTENSIONS[slug] ?? []

export const algorithmsForExtension = (to: string) =>
  Object.entries(ALGORITHM_EXTENSIONS)
    .filter(([, extensions]) => extensions.some((extension) => extension.to === to))
    .map(([slug]) => slug)
