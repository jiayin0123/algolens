export type DeadlockEvent = 'acquire' | 'block' | 'release' | 'wake' | 'deadlock' | 'done'

export type ThreadStatus = 'running' | 'blocked' | 'done'

export interface DeadlockThread {
  id: string
  name: string
  status: ThreadStatus
  blocked_on: string | null
  held: string[]
}

export interface LockInfo {
  name: string
  held_by: string | null
  waiting: string[]
}

export interface DeadlockState {
  kind: 'deadlock'
  threads: DeadlockThread[]
  locks: LockInfo[]
  /** 等待关系：[等待者, 持有者] */
  wait_for: [string, string][]
  /** 检测到的环（线程 id 序列） */
  cycle: string[]
  deadlocked: boolean
}

export interface DeadlockStep {
  step: number
  event: DeadlockEvent
  thread_id: string | null
  description: string
  state: DeadlockState
  highlights: string[]
}

export interface DeadlockDemoSummary {
  slug: string
  title: string
  summary: string
  outcome: 'deadlock' | 'safe'
}

export interface DeadlockRunResponse {
  slug: string
  title: string
  summary: string
  outcome: 'deadlock' | 'safe'
  /** 刻意安排的执行顺序，页面上要展示出来 */
  script: string[]
  steps: DeadlockStep[]
  total_steps: number
}

export const DEADLOCK_EVENT_LABEL: Record<DeadlockEvent, string> = {
  acquire: '获得锁',
  block: '阻塞',
  release: '释放',
  wake: '唤醒',
  deadlock: '死锁',
  done: '结束',
}

export const THREAD_STATUS_LABEL: Record<ThreadStatus, string> = {
  running: '运行中',
  blocked: '阻塞',
  done: '已结束',
}

/** 线程身份色：贯穿卡片、图节点、边 */
export const THREAD_COLORS = ['var(--accent)', 'var(--viz-compare)', 'var(--viz-sorted)']

export function threadColor(id: string, all: string[]): string {
  const index = all.indexOf(id)
  return THREAD_COLORS[(index < 0 ? 0 : index) % THREAD_COLORS.length]
}