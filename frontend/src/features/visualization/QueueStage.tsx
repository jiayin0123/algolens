import { cn } from '../../lib/cn'
import { indicesOf, type QueueState, type Step } from '../../types/step'

const LEGEND = [
  { kind: 'active', label: '入队', tone: 'bg-viz-visited' },
  { kind: 'swap', label: '出队', tone: 'bg-viz-swap' },
  { kind: 'pivot', label: '查看队首', tone: 'bg-viz-pivot' },
]

/**
 * 队列：横向排列，队首在左、队尾在右。
 * 横向是刻意的——"排队"这个动作在横向上才像一条队伍。
 */
export function QueueStage({ step, kinds }: { step: Step; kinds?: string[] }) {
  const state = step.state as QueueState
  const items = state.items

  const enqueued = indicesOf(step, 'active', 'queue')
  const dequeued = indicesOf(step, 'swap', 'queue')
  const peeked = indicesOf(step, 'pivot', 'queue')

  const toneOf = (index: number) => {
    if (dequeued.includes(index)) return 'border-viz-swap/60 bg-viz-swap/12 text-viz-swap'
    if (peeked.includes(index)) return 'border-viz-pivot/60 bg-viz-pivot/12 text-viz-pivot'
    if (enqueued.includes(index)) return 'border-viz-visited/60 bg-viz-visited/12 text-viz-visited'
    if (index === 0) return 'border-line-strong bg-surface text-ink'
    return 'border-line bg-canvas-subtle text-ink-2'
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">队列</span>
          <span className="tabular font-mono text-data text-ink-3">size = {items.length}</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {items.length === 0 ? '空队列' : 'FIFO · 先进先出'}
        </span>
      </div>

      <div className="flex min-h-[300px] flex-col justify-center px-6 py-6">
        <div className="flex flex-wrap items-center gap-2">
          {items.map((value, index) => (
            <div
              key={`${index}-${String(value)}`}
              data-queue-cell
              className={cn(
                'flex size-14 shrink-0 items-center justify-center rounded-[5px] border font-mono text-[15px] transition-colors duration-[var(--dur-base)]',
                toneOf(index),
              )}
            >
              {String(value)}
            </div>
          ))}

          {items.length === 0 && (
            <div className="flex h-14 w-full items-center justify-center rounded-[5px] border border-dashed border-line font-mono text-[11px] text-ink-3">
              空
            </div>
          )}
        </div>

        {/* 队首 / 队尾标记 */}
        {items.length > 0 && (
          <div className="mt-2 flex items-center justify-between font-mono text-[10.5px] text-ink-3">
            <span>↑ 队首（先出）</span>
            {items.length > 1 && <span>队尾（后进） ↑</span>}
          </div>
        )}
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