/**
 * 自定义代码区的协议（前端镜像）。
 * 对应 backend/app/schemas/playground.py，字段改动必须两边同步。
 */

import type { Frame } from './function'
import type { Highlight, State } from './step'

export type PlaygroundEvent = 'call' | 'line' | 'return' | 'done' | 'error'

export interface PlaygroundError {
  /** SyntaxError / IndexError / Timeout / RecursionError… */
  type: string
  message: string
  /** 1 起；语法错误也能给出 */
  line: number | null
  detail: string | null
}

export interface PlaygroundView {
  /** 变量名，显示在卫星卡和图标题上 */
  name: string
  state: State
  role: 'main' | 'extra'
}

export interface PlaygroundStep {
  step: number
  event: PlaygroundEvent
  code_line: number
  frame_id: string | null
  description: string
  frames: Frame[]
  globals: Record<string, string>
  /** 主舞台画的东西；null 表示没有可画的数据结构 */
  viz: State | null
  /** 主舞台对应的变量名 */
  viz_name: string | null
  /** 全部候选（主舞台排第一）。点卫星卡可以把它升成主舞台 */
  views: PlaygroundView[]
  highlights: Highlight[]
  /** 到这一步为止的全部输出（完整快照） */
  output: string[]
  changed: string[]
}

export interface PlaygroundResponse {
  language: 'python'
  code_lines: string[]
  steps: PlaygroundStep[]
  total_steps: number
  truncated: boolean
  duration_ms: number
  output: string[]
  error: PlaygroundError | null
  /** 代码只定义了函数、没有调用时，后端自动喂了一列默认数据 */
  auto_call: string | null
}

export const PLAYGROUND_EVENT_LABEL: Record<PlaygroundEvent, string> = {
  call: '调用',
  line: '执行',
  return: '返回',
  done: '结束',
  error: '出错',
}

/** 默认代码：一行就够看到"运行 → 输出"这条链路 */
export const DEFAULT_CODE = 'print("hello AlgoLens")\n'
