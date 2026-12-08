export type HighlightLegendKind = 'compare' | 'swap' | 'pivot' | 'active' | 'sorted'

export interface KindMeta {
  label: string
  tone: string
}

/**
 * 高亮语义 → 颜色 + 中文标签。
 * 图例由算法实际用到的高亮类型决定，而不是写死一条：
 * 这样冒泡的页面不会出现"写入"，插入排序的页面也不会出现"交换"。
 */
export const KIND_META: Record<string, KindMeta> = {
  compare: { label: '比较', tone: 'bg-viz-compare' },
  swap: { label: '交换', tone: 'bg-viz-swap' },
  pivot: { label: '选定', tone: 'bg-viz-pivot' },
  active: { label: '写入', tone: 'bg-viz-visited' },
  sorted: { label: '已排序', tone: 'bg-viz-sorted' },
}

/** 图例的固定展示顺序，与算法无关 */
export const KIND_ORDER: HighlightLegendKind[] = [
  'compare',
  'swap',
  'pivot',
  'active',
  'sorted',
]