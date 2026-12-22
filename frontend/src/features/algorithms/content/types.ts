import type { Difficulty } from '../catalog'

/** 复杂度曲线的标识，用于在图上高亮当前算法的那条线 */
export type ComplexityCurve = '1' | 'log n' | 'n' | 'n log n' | 'n2'

export interface Complexity {
  best: string
  avg: string
  worst: string
  space: string
  /** null 表示这个维度对该算法不适用（例如查找算法没有"稳定性"） */
  stable: boolean | null
  /** 代表这个算法的一条曲线（用平均复杂度） */
  curve: ComplexityCurve
  /** 每一档的解释必须跟算法走，不能写死在页面里 */
  notes: {
    best: string
    avg: string
    worst: string
    space: string
  }
}

export interface AlgorithmContent {
  slug: string
  title: string
  en: string
  categoryName: string
  difficulty: Difficulty
  summary: string
  /** 输入形状决定用哪个输入面板与参数模型 */
  inputKind?: 'array' | 'search' | 'tree-target' | 'brackets' | 'josephus' | 'graph' | 'text'
  /** 数组类算法的默认输入（不填就用冒泡排序的默认数组） */
  defaultItems?: number[]
  /** text / brackets 类算法的默认文本 */
  defaultText?: string
  /** text 输入框的标题、占位符和提示 */
  textLabel?: string
  textPlaceholder?: string
  textHint?: string
  /** 图论算法的默认边表与起点 */
  defaultEdges?: string
  defaultStart?: string
  /** 覆盖矩阵/树渲染器的标题与提示 */
  visualTitle?: string
  visualHint?: string
  /** 页面上的"试一试"引导：给一个反直觉的观察点，按钮直接套用预设输入 */
  insight?: {
    title: string
    body: string
    /** 点击按钮套用的预设输入 */
    preset: 'reverse' | 'sorted' | 'equal'
    cta: string
  }

  complexity: Complexity
  principle: { title: string; body: string }[]
  pitfalls: string[]
}
