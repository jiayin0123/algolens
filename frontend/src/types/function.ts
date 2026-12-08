export type FunctionEvent = 'call' | 'line' | 'return' | 'done'

export interface Frame {
  /** f1/f2…，单调递增，递归时也不重复 */
  id: string
  function: string
  /** 该帧当前执行行，1 起；模块帧可能为 0 */
  line: number
  /** 变量名 → 显示值（后端已格式化成字符串） */
  locals: Record<string, string>
  returned: string | null
  status: 'running' | 'returned'
}

export interface FunctionState {
  kind: 'call-stack'
  /** 栈底在前、栈顶在末尾 */
  frames: Frame[]
  globals: Record<string, string>
}

export interface FunctionStep {
  step: number
  event: FunctionEvent
  code_line: number
  frame_id: string | null
  description: string
  state: FunctionState
  /** 本步新增/变化的变量名 */
  changed: string[]
}

export interface FunctionRunResponse {
  slug: string
  title: string
  language: 'python'
  code_lines: string[]
  steps: FunctionStep[]
  total_steps: number
}

export interface FunctionSummaryItem {
  slug: string
  title: string
  summary: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  topic: string
  available: boolean
}

export interface FunctionDetail {
  slug: string
  title: string
  summary: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  /** 所属主题，面包屑与徽章用 */
  topic: string
  topic_name: string
  code_lines: string[]
}

export interface FunctionTopic {
  id: string
  name: string
  en: string
  summary: string
  available: boolean
  slugs: string[]
}

export const EVENT_LABEL: Record<FunctionEvent, string> = {
  call: '调用',
  line: '执行',
  return: '返回',
  done: '结束',
}