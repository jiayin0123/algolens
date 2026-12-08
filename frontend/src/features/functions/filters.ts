import type { FilterOption } from '../steps/StepFilterBar'
import type { FunctionStep } from '../../types/function'

export type FunctionFilterId = 'all' | 'boundary'

const BOUNDARY_EVENTS = new Set(['call', 'return', 'done'])

/**
 * 函数页的步骤筛选。
 *
 * 和算法页的区别：函数的"噪声"是逐行执行（line），
 * 真正承载故事的是**调用和返回**——递归尤其如此。
 * 所以这里筛掉 line，只留下栈变化的那些帧。
 *
 * 首尾一定要留：没有第一帧就没有初始栈，没有最后一帧就没有结论。
 */
export function applyFunctionFilter(
  steps: FunctionStep[],
  id: FunctionFilterId,
): FunctionStep[] {
  if (id === 'all' || steps.length === 0) return steps

  const filtered = steps.filter((step) => BOUNDARY_EVENTS.has(step.event))
  const first = steps[0]
  const last = steps[steps.length - 1]
  if (filtered[0] !== first) filtered.unshift(first)
  if (filtered[filtered.length - 1] !== last) filtered.push(last)
  return filtered
}

export function functionFilterOptions(steps: FunctionStep[]): FilterOption<FunctionFilterId>[] {
  const options: FilterOption<FunctionFilterId>[] = [
    { id: 'all', label: '全部', count: steps.length },
  ]
  if (steps.length < 6) return options

  const boundary = applyFunctionFilter(steps, 'boundary')
  if (boundary.length <= steps.length - 2) {
    options.push({ id: 'boundary', label: '只看调用与返回', count: boundary.length })
  }
  return options
}