import { cn } from '../../lib/cn'
import { EVENT_LABEL, formatCell, type Step } from '../../types/step'

/**
 * 事件类型用「彩色圆点 + 中性文字」表达，而不是彩色文字。
 * 两个理由：
 * 1. 语义色（琥珀、玫红）作为 12px 文字贴在面板上没有 4.5:1；
 * 2. 只靠颜色区分对红绿色盲不友好，圆点是冗余线索。
 */
const EVENT_DOT: Record<Step['event_type'], string> = {
  init: 'bg-ink-3',
  compare: 'bg-viz-compare',
  swap: 'bg-viz-swap',
  write: 'bg-viz-compare',
  mark_sorted: 'bg-viz-sorted',
  select: 'bg-viz-pivot',
  recurse: 'bg-accent',
  push: 'bg-viz-visited',
  pop: 'bg-viz-swap',
  enqueue: 'bg-viz-visited',
  dequeue: 'bg-viz-swap',
  peek: 'bg-viz-pivot',
  visit: 'bg-viz-sorted',
  relax: 'bg-viz-compare',
  line: 'bg-ink-3',
  done: 'bg-viz-sorted',
}

export function StepPanel({ step, total }: { step: Step; total: number }) {
  const entries = Object.entries(step.variables)

  return (
    <div className="overflow-hidden rounded-md border border-line bg-surface">
      <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="text-body-sm font-medium text-ink">第 {step.step} 步</span>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
            <span className={cn('size-1.5 rounded-full', EVENT_DOT[step.event_type])} aria-hidden />
            {EVENT_LABEL[step.event_type]}
          </span>
        </div>
        <span className="tabular font-mono text-data text-ink-3">共 {total} 步</span>
      </div>

      <p className="px-4 py-4 text-body text-ink">{step.description}</p>

      <div className="border-t border-line px-4 py-3">
        <p className="text-label uppercase text-ink-3">变量</p>
        <dl className="mt-2 grid grid-cols-2 gap-2">
          {entries.map(([name, value]) => (
            <div
              key={name}
              className="flex items-baseline justify-between gap-2 rounded-sm bg-canvas-subtle px-2.5 py-1.5"
            >
              <dt className="font-mono text-[12px] text-ink-3">{name}</dt>
              <dd className="tabular font-mono text-[12px] text-ink">{formatCell(value)}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  )
}