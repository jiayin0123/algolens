/** 排序类算法的输入预设。面板和页面上的"引导按钮"共用同一套生成逻辑，避免两处不一致。 */

export type PresetId = 'reverse' | 'sorted' | 'equal'

export const PRESETS: { id: PresetId; label: string; hint: string }[] = [
  { id: 'reverse', label: '逆序', hint: '完全逆序：每一对都要交换' },
  { id: 'sorted', label: '已有序', hint: '已经排好序：多数算法会提前结束' },
  { id: 'equal', label: '全相同', hint: '所有元素相等：看算法怎么处理重复值' },
]

export function makePreset(id: PresetId, size: number): number[] {
  switch (id) {
    case 'reverse':
      return Array.from({ length: size }, (_, index) => (size - index) * 10)
    case 'sorted':
      return Array.from({ length: size }, (_, index) => (index + 1) * 10)
    case 'equal':
      return Array<number>(size).fill(40)
    default:
      return []
  }
}