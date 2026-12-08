import { cn } from '../../lib/cn'
import { indicesOf, type StackState, type Step } from '../../types/step'

const LEGEND = [
  { kind: 'active', label: '入栈', tone: 'bg-viz-visited' },
  { kind: 'swap', label: '出栈', tone: 'bg-viz-swap' },
  { kind: 'pivot', label: '查看栈顶', tone: 'bg-viz-pivot' },
]

/**
 * 栈：竖向排列，栈顶在上。
 * 竖向是刻意的——"压"和"弹"这个动作在竖向上才有物理直觉。
 */
export function StackStage({ step, kinds }: { step: Step; kinds?: string[] }) {
  const state = step.state as StackState
  const items = state.items
  const top = items.length - 1

  const pushed = indicesOf(step, 'active', 'stack')
  const popped = indicesOf(step, 'swap', 'stack')
  const peeked = indicesOf(step, 'pivot', 'stack')

  const toneOf = (index: number) => {
    if (popped.includes(index)) return 'border-viz-swap/60 bg-viz-swap/12 text-viz-swap'
    if (peeked.includes(index)) return 'border-viz-pivot/60 bg-viz-pivot/12 text-viz-pivot'
    if (pushed.includes(index)) return 'border-viz-visited/60 bg-viz-visited/12 text-viz-visited'
    if (index === top) return 'border-line-strong bg-surface text-ink'
    return 'border-line bg-canvas-subtle text-ink-2'
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">栈</span>
          <span className="tabular font-mono text-data text-ink-3">size = {items.length}</span>
        </div>
        <span
          className={cn(
            'rounded-full px-2 py-0.5 font-mono text-[11px]',
            items.length === 0 ? 'bg-canvas-subtle text-ink-3' : 'bg-canvas-subtle text-ink-2',
          )}
        >
          {items.length === 0 ? '空栈' : 'LIFO · 后进先出'}
        </span>
      </div>

      <div className="flex min-h-[300px] items-end justify-center gap-8 px-5 py-5">
        {/* 栈本体：从下往上画。
            宽度用固定值而不是百分比——栈本来就窄，拉宽会把方块变成色条。 */}
        <div className="flex w-[168px] flex-col-reverse gap-1.5">
          {items.map((value, index) => (
            <div
              key={`${index}-${String(value)}`}
              data-stack-cell
              className={cn(
                'flex h-11 items-center justify-center rounded-[5px] border font-mono text-[14px] transition-colors duration-[var(--dur-base)]',
                toneOf(index),
              )}
            >
              {String(value)}
            </div>
          ))}

          {/* 空栈时给一个底板，避免整块区域空荡 */}
          {items.length === 0 && (
            <div className="flex h-11 items-center justify-center rounded-[5px] border border-dashed border-line font-mono text-[11px] text-ink-3">
              空
            </div>
          )}
        </div>

        {/* 右侧标注：栈顶 / 栈底 */}
        <div className="flex flex-col justify-between self-stretch py-1 font-mono text-[11px] text-ink-3">
          <span className="flex items-center gap-1.5">
            <span className="h-px w-4 bg-line-strong" aria-hidden />
            栈顶 top
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-px w-4 bg-line-strong" aria-hidden />
            栈底 base
          </span>
        </div>
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
        {LEGEND.filter((item) => !kinds || kinds.includes(item.kind)).map((item) => (
          <span key={item.label} className="flex items-center gap-1.5 text-[11px] text-ink-3">
            <span className={cn('size-2 rounded-full', item.tone)} aria-hidden />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  )
}