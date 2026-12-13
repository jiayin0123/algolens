import { cn } from '../../lib/cn'
import type { Frame, FunctionStep } from '../../types/function'

const EVENT_TONE: Record<FunctionStep['event'], string> = {
  call: 'bg-viz-visited',
  line: 'bg-ink-3',
  return: 'bg-viz-sorted',
  done: 'bg-ink-3',
}

/** 一帧的卡片。变量就显示在帧内——一个帧本来就是"函数 + 它的局部变量"。 */
function FrameCard({
  frame,
  isTop,
  changed,
  isNew,
  isReturning,
}: {
  frame: Frame
  isTop: boolean
  changed: string[]
  isNew: boolean
  isReturning: boolean
}) {
  const isModule = frame.function === '<module>'
  const entries = Object.entries(frame.locals)

  return (
    <div
      data-frame
      data-frame-id={frame.id}
      data-frame-status={frame.status}
      className={cn(
        'rounded-md border px-3.5 py-2.5 transition-colors duration-[var(--dur-base)]',
        isReturning
          ? 'frame-returned border-viz-sorted/50 bg-viz-sorted/6'
          : isTop
            ? 'border-line-strong bg-surface shadow-soft'
            : 'border-line bg-canvas-subtle/60',
        isNew && !isReturning && 'frame-enter',
      )}
    >
      <div className="flex items-baseline justify-between gap-2">
        <div className="flex items-baseline gap-2">
          <span className="font-mono text-[13px] font-medium text-ink">
            {isModule ? '全局作用域' : `${frame.function}()`}
          </span>
          {isModule && (
            <span className="font-mono text-[10px] text-ink-3">模块级</span>
          )}
        </div>
        {isTop && !isReturning && (
          <span className="rounded-full bg-accent-subtle px-1.5 py-0.5 font-mono text-[10px] text-accent">
            栈顶
          </span>
        )}
        {isReturning && (
          <span className="rounded-full bg-viz-sorted/15 px-1.5 py-0.5 font-mono text-[10px] text-viz-sorted">
            已返回
          </span>
        )}
      </div>

      {/* 变量列表 */}
      {entries.length > 0 ? (
        <dl className="mt-1.5 space-y-0.5">
          {entries.map(([name, value]) => (
            <div
              key={name}
              className={cn(
                'flex items-baseline justify-between gap-3 rounded-[3px] px-1.5 py-0.5',
                changed.includes(name) && 'value-flash',
              )}
            >
              <dt className="font-mono text-[11.5px] text-ink-3">{name}</dt>
              <dd className="truncate font-mono text-[11.5px] text-ink" title={value}>
                {value}
              </dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="mt-1.5 px-1.5 font-mono text-[11px] text-ink-3">暂无变量</p>
      )}

      {/* 返回值：单独一行，颜色区分 */}
      {frame.returned !== null && (
        <div className="mt-1.5 flex items-baseline justify-between gap-3 rounded-[3px] bg-viz-sorted/10 px-1.5 py-1">
          <span className="font-mono text-[11px] text-viz-sorted">return</span>
          <span className="truncate font-mono text-[11.5px] text-viz-sorted" title={frame.returned}>
            {frame.returned}
          </span>
        </div>
      )}
    </div>
  )
}

/**
 * 一堆栈帧的卡片列表。栈顶渲染在最上面（和 IDE 调试器的习惯一致）。
 *
 * 抽出来是因为自定义代码区在没有可画的数据结构时，
 * 也要退回这个视图——两边共用同一套帧的视觉语言，不要各写一份。
 */
export function FrameStack({
  frames,
  event,
  changed,
  emptyText = '调用栈已清空 · 脚本执行完毕',
}: {
  frames: Frame[]
  event: FunctionStep['event']
  changed: string[]
  emptyText?: string
}) {
  const ordered = [...frames].reverse()

  if (ordered.length === 0) {
    return (
      <div className="flex h-[220px] items-center justify-center rounded-sm border border-dashed border-line font-mono text-[11px] text-ink-3">
        {emptyText}
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {ordered.map((frame, index) => {
        const isTop = index === 0
        const isReturning = frame.status === 'returned' && event === 'return'
        return (
          <FrameCard
            key={frame.id}
            frame={frame}
            isTop={isTop}
            changed={changed}
            isNew={event === 'call' && isTop}
            isReturning={isReturning}
          />
        )
      })}
    </div>
  )
}

/**
 * 调用栈主视觉。
 *
 * 栈顶渲染在最上面（和 IDE 调试器的习惯一致），越往下越"老"。
 * 返回中的帧不立刻消失，而是变绿、显示返回值，然后淡出——
 * 否则返回值一闪而过，学生根本看不到。
 */
export function CallStackStage({ step }: { step: FunctionStep }) {
  const frames = step.state.frames

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">调用栈</span>
          <span className="tabular font-mono text-data text-ink-3">
            深度 {frames.length}
          </span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {EVENT_LABEL_SHORT[step.event]}
        </span>
      </div>

      <div className="min-h-[320px] px-4 py-3.5">
        <FrameStack frames={frames} event={step.event} changed={step.changed} />
      </div>

      {/* 图例：三种变量状态 */}
      <div className="flex flex-wrap items-center gap-4 border-t border-line px-5 py-2.5">
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className={cn('size-2 rounded-full', EVENT_TONE[step.event])} aria-hidden />
          {EVENT_LABEL_SHORT[step.event]}
        </span>
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className="size-2 rounded-full bg-accent" aria-hidden />
          本步变化的变量
        </span>
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className="size-2 rounded-full bg-viz-sorted" aria-hidden />
          返回值
        </span>
      </div>
    </div>
  )
}

const EVENT_LABEL_SHORT: Record<FunctionStep['event'], string> = {
  call: '函数调用',
  line: '执行一行',
  return: '函数返回',
  done: '执行结束',
}