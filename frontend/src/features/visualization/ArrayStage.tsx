import { cn } from '../../lib/cn'
import { EVENT_LABEL, indicesOf, type ArrayState, type Step } from '../../types/step'
import { KIND_META, KIND_ORDER } from './vizKinds'

const STAGE_HEIGHT = 300
const MAX_BAR_HEIGHT = 226
/** 单根柱子的最大宽度：再宽就只是"色块"，看不出是柱状图了 */
const MAX_BAR_WIDTH = 128

const BAR_TONE = {
  idle: 'bg-viz-default',
  compare: 'bg-viz-compare',
  swap: 'bg-viz-swap',
  pivot: 'bg-viz-pivot',
  active: 'bg-viz-visited',
  sorted: 'bg-viz-sorted',
} as const

export function ArrayStage({ step, kinds }: { step: Step; kinds?: string[] }) {
  // Visualizer 已经按 state.kind 分过流，这里可以安全收窄
  const state = step.state as ArrayState
  const items = state.items.map(Number)
  const n = items.length
  const max = Math.max(...items, 1)
  const slot = 100 / n

  const compare = new Set(indicesOf(step, 'compare'))
  const swap = new Set(indicesOf(step, 'swap'))
  const pivot = new Set(indicesOf(step, 'pivot'))
  const active = new Set(indicesOf(step, 'active'))
  const sorted = new Set(indicesOf(step, 'sorted'))

  const toneOf = (index: number) => {
    if (swap.has(index)) return 'swap'
    // 基准优先级高于比较：快排里每个元素都在和基准比较，
    // 如果基准被染成"比较色"，观众就找不到锚点了
    if (pivot.has(index)) return 'pivot'
    if (compare.has(index)) return 'compare'
    if (active.has(index)) return 'active'
    if (sorted.has(index)) return 'sorted'
    return 'idle'
  }

  const legend = (kinds && kinds.length > 0 ? kinds : KIND_ORDER)
    .map((kind) => KIND_META[kind])
    .filter(Boolean)

  const span = state.span ?? null
  const aux = state.aux ?? null
  const hasAux = Boolean(aux && aux.length > 0)

  // 有辅助数组时把主舞台压矮，腾出一行给暂存区
  const stageHeight = hasAux ? 210 : STAGE_HEIGHT
  const barMax = hasAux ? 130 : MAX_BAR_HEIGHT

  const auxCompare = new Set(indicesOf(step, 'compare', 'aux'))

  // 舞台变宽后柱子会被拉得很胖。给绘图区一个宽度上限后居中，
  // 柱子保持可读的宽高比，而不是跟着容器无限拉伸。
  const plotMaxWidth = Math.max(n * MAX_BAR_WIDTH, 320)

  const pointers: { label: string; index: number; tone: string }[] = []
  if (typeof step.variables.j === 'number') {
    pointers.push({ label: 'j', index: step.variables.j, tone: 'text-viz-compare' })
  }
  if (typeof step.variables.i === 'number') {
    pointers.push({ label: 'i', index: step.variables.i, tone: 'text-ink-2' })
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">数组</span>
          <span className="tabular font-mono text-data text-ink-3">n = {n}</span>
          {span && (
            <span className="tabular rounded-full bg-accent-subtle px-2 py-0.5 font-mono text-[11px] text-accent">
              区间 {span[0]}–{span[1]}
            </span>
          )}
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {EVENT_LABEL[step.event_type]}
        </span>
      </div>

      <div className="px-5 pt-6 pb-2">
        <div className="relative mx-auto" style={{ height: stageHeight, maxWidth: plotMaxWidth }}>
          {/* 基线 */}
          <div className="absolute inset-x-0 bottom-0 h-px bg-line" aria-hidden />

          {/* 递归区间：当前正在处理的子数组（底色 + 基线处的一条下划线） */}
          {span && (
            <div
              className="pointer-events-none absolute inset-y-0 rounded-t-[3px] border-b-2 border-accent/40 bg-accent/[0.07] transition-[left,width] duration-[var(--dur-slow)] ease-[var(--ease-out)]"
              style={{
                left: `${span[0] * slot}%`,
                width: `${(span[1] - span[0] + 1) * slot}%`,
              }}
              aria-hidden
            />
          )}

          {items.map((value, index) => {
            const height = Math.max(6, Math.round((value / max) * barMax))
            return (
              <div
                key={index}
                data-bar
                className="absolute bottom-0 flex flex-col items-center"
                style={{ left: `${index * slot}%`, width: `calc(${slot}% - 6px)`, marginLeft: 3 }}
              >
                <span className="tabular mb-1 font-mono text-[11px] text-ink-3">{value}</span>
                <div
                  className={cn(
                    'w-full rounded-t-[3px] transition-[height,background-color] duration-[var(--dur-slow)] ease-[var(--ease-out)]',
                    BAR_TONE[toneOf(index)],
                  )}
                  style={{ height }}
                />
              </div>
            )
          })}
        </div>

        {/* 辅助数组：归并排序的暂存区 */}
        {hasAux && aux && (
          <div>
            <p className="mx-auto mt-2 font-mono text-[10px] tracking-wide text-ink-3" style={{ maxWidth: plotMaxWidth }}>辅助数组</p>
            <div className="relative mx-auto mt-1 h-7" style={{ maxWidth: plotMaxWidth }}>
              {aux.map((value, index) => (
                <div
                  key={index}
                  className={cn(
                    'absolute inset-y-0 flex items-center justify-center rounded-[3px] border font-mono text-[11px] transition-colors duration-[var(--dur-base)]',
                    auxCompare.has(index)
                      ? 'border-viz-compare/50 bg-viz-compare/10 text-viz-compare'
                      : 'border-line bg-canvas-subtle text-ink-3',
                    // 当前合并区间之外的格子只是"残留值"，压低存在感
                    span && (index < span[0] || index > span[1]) ? 'opacity-40' : '',
                  )}
                  style={{
                    left: `${index * slot}%`,
                    width: `calc(${slot}% - 6px)`,
                    marginLeft: 3,
                  }}
                >
                  {String(value)}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 指针层：紧贴基线下方，与图例之间有明确空白 */}
        <div className="relative mx-auto mt-2.5 h-5" style={{ maxWidth: plotMaxWidth }}>
          {pointers.map((pointer) => (
            <span
              key={pointer.label}
              className={cn(
                'absolute -translate-x-1/2 transition-[left] duration-[var(--dur-slow)] ease-[var(--ease-out)]',
                'rounded-[4px] px-1.5 font-mono text-[10px] leading-4',
                pointer.label === 'j' ? 'bg-viz-compare/15' : 'bg-canvas-subtle',
                pointer.tone,
              )}
              style={{ left: `${(pointer.index + 0.5) * slot}%` }}
            >
              {pointer.label}
            </span>
          ))}
        </div>
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
        {legend.map((item) => (
          <span key={item.label} className="flex items-center gap-1.5 text-[11px] text-ink-3">
            <span className={cn('size-2 rounded-full', item.tone)} aria-hidden />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  )
}
