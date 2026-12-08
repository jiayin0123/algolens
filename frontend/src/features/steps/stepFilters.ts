import type { Step } from '../../types/step'

export type FilterId = 'all' | 'key' | 'mutation'

export interface FilterOption {
  id: FilterId
  label: string
  /** 筛选后剩多少步 */
  count: number
}

/** 关键步 = 去掉"比较"这类高频噪声 */
const KEY_EVENTS = new Set([
  'init',
  'swap',
  'write',
  'mark_sorted',
  'select',
  'recurse',
  'push',
  'pop',
  'enqueue',
  'dequeue',
  'visit',
  'done',
])

/** 真正改变了数据结构的动作。冒泡里是交换，插入/归并里是写入。 */
const MUTATION_EVENTS = new Set(['swap', 'write'])

/**
 * 按事件类型过滤步骤。
 *
 * 为什么要这个：冒泡排序 48 步里有三十多次"比较"，节奏被拖得很慢。
 * 只看交换的话十几步就讲完了——同一份数据，换一种讲法。
 *
 * 过滤只改变"看哪些帧"，不改变帧本身：每个保留下来的步骤
 * 仍然是完整快照，代码行和状态依然一一对应。
 */
export function applyFilter(steps: Step[], id: FilterId): Step[] {
  if (id === 'all' || steps.length === 0) return steps

  const keep = id === 'key' ? KEY_EVENTS : MUTATION_EVENTS
  const filtered = steps.filter((step) => keep.has(step.event_type))

  // 首尾一定要留：没有第一帧就看不到初始数组，没有最后一帧就没有结论
  const first = steps[0]
  const last = steps[steps.length - 1]
  if (filtered[0] !== first) filtered.unshift(first)
  if (filtered[filtered.length - 1] !== last) filtered.push(last)

  return filtered
}

/** 哪些筛选值得出现：筛完至少要有 3 步，否则没什么可看的 */
export function availableFilters(steps: Step[]): FilterOption[] {
  const options: FilterOption[] = [{ id: 'all', label: '全部', count: steps.length }]
  if (steps.length < 6) return options

  const key = applyFilter(steps, 'key')
  const mutation = applyFilter(steps, 'mutation')

  if (key.length <= steps.length - 2) {
    options.push({ id: 'key', label: '关键步', count: key.length })
  }

  // 标签跟着算法走：排序类大多是交换，插入/归并是写入
  const swaps = steps.filter((step) => step.event_type === 'swap').length
  const writes = steps.filter((step) => step.event_type === 'write').length
  if (mutation.length >= 3 && mutation.length < key.length) {
    options.push({
      id: 'mutation',
      label: swaps >= writes ? '只看交换' : '只看写入',
      count: mutation.length,
    })
  }

  return options
}