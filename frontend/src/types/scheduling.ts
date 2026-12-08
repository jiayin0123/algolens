export type OsEvent = 'admit' | 'dispatch' | 'preempt' | 'complete' | 'idle' | 'done'

export type ProcessRunState = 'new' | 'ready' | 'running' | 'terminated'

export interface ProcessSnapshot {
  pid: string
  arrival: number
  burst: number
  priority: number
  remaining: number
  state: ProcessRunState
  wait: number
  start: number | null
  finish: number | null
}

export interface GanttSlice {
  pid: string
  start: number
  end: number
}

export interface ScheduleState {
  kind: 'schedule'
  time: number
  processes: ProcessSnapshot[]
  cpu: string | null
  ready: string[]
  gantt: GanttSlice[]
  quantum_left: number | null
}

export interface ScheduleStep {
  step: number
  event: OsEvent
  description: string
  state: ScheduleState
  highlights: string[]
}

export interface ProcessMetrics {
  pid: string
  arrival: number
  burst: number
  start: number | null
  finish: number | null
  wait: number
  turnaround: number
  response: number
}

export interface ScheduleMetrics {
  processes: ProcessMetrics[]
  avg_wait: number
  avg_turnaround: number
  avg_response: number
  cpu_utilization: number
  makespan: number
}

export interface ScheduleRunResponse {
  slug: string
  label: string
  description: string
  steps: ScheduleStep[]
  total_steps: number
  metrics: ScheduleMetrics
  quantum: number
  truncated: boolean
}

export interface SchedulingAlgorithm {
  slug: string
  label: string
  description: string
  preemptive: boolean
  hint: string
}

export interface ProcessSpec {
  pid: string
  arrival: number
  burst: number
  priority: number
}

export interface CompareEntry {
  slug: string
  label: string
  metrics: ScheduleMetrics
  gantt: GanttSlice[]
}

export interface CompareResponse {
  quantum: number
  processes: ProcessSpec[]
  entries: CompareEntry[]
}

export const OS_EVENT_LABEL: Record<OsEvent, string> = {
  admit: '到达',
  dispatch: '调度',
  preempt: '抢占',
  complete: '完成',
  idle: '空闲',
  done: '结束',
}

export const PROCESS_STATE_LABEL: Record<ProcessRunState, string> = {
  new: '新建',
  ready: '就绪',
  running: '运行',
  terminated: '终止',
}

/** 进程身份色：贯穿 Gantt、状态板、进程表 */
export const PROCESS_COLORS = [
  'var(--accent)',
  'var(--viz-compare)',
  'var(--viz-sorted)',
  'var(--viz-swap)',
  'var(--viz-visited)',
  'var(--viz-pivot)',
  'var(--viz-path)',
  'var(--text-tertiary)',
]

export function colorOf(pid: string, all: string[]): string {
  const index = all.indexOf(pid)
  return PROCESS_COLORS[(index < 0 ? 0 : index) % PROCESS_COLORS.length]
}