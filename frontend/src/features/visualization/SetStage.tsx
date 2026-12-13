import { cn } from '../../lib/cn'
import { formatCell, type SetState, type Step } from '../../types/step'

/**
 * 集合。没有顺序，所以不画下标，只画标签——
 * 加了下标反而会暗示"第一个、第二个"，而集合本来就没有这个语义。
 */
export function SetStage({ step }: { step: Step }) {
  const state = step.state as SetState
  const hot = new Set(
    step.highlights
      .filter((highlight) => highlight.target.startsWith('set['))
      .map((highlight) => highlight.target.slice(4, -1)),
  )

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">集合</span>
          <span className="tabular font-mono text-data text-ink-3">{state.items.length} 个元素</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          无序
        </span>
      </div>

      <div className="flex min-h-[120px] flex-wrap content-start gap-1.5 px-5 py-4">
        {state.items.length === 0 ? (
          <p className="font-mono text-[11px] text-ink-3">空集合</p>
        ) : (
          state.items.map((item, index) => (
            <span
              key={`${index}-${String(item)}`}
              className={cn(
                'inline-flex items-center rounded-[3px] border px-2 py-1 font-mono text-[12px] transition-colors duration-[var(--dur-base)]',
                hot.has(String(index))
                  ? 'border-viz-visited/60 bg-viz-visited/15 text-ink'
                  : 'border-line bg-canvas-subtle text-ink-2',
              )}
            >
              {formatCell(item)}
            </span>
          ))
        )}
        {state.truncated && <span className="font-mono text-[11px] text-ink-3">…</span>}
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className="size-2 rounded-full bg-viz-visited" aria-hidden />
          刚刚加入
        </span>
      </div>
    </div>
  )
}
