import { cn } from '../../lib/cn'
import type { Step, TextState } from '../../types/step'

/**
 * 字符串：按字符格画。
 *
 * 为什么不复用柱状图：柱子的高度对字符毫无意义，而且"每个字符占一格"
 * 这个最重要的信息会丢。这里每格一个字符、下面标下标，
 * 切片 / 反转 / 逐字符替换都能一眼看出来。
 */
export function TextStage({ step }: { step: Step }) {
  const state = step.state as TextState
  const hot = new Set(
    step.highlights
      .filter((highlight) => highlight.target.startsWith('text['))
      .map((highlight) => Number(highlight.target.slice(5, -1))),
  )

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">字符串</span>
          <span className="tabular font-mono text-data text-ink-3">{state.chars.length} 个字符</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          str
        </span>
      </div>

      <div className="flex flex-wrap gap-1 px-5 py-4">
        {state.chars.length === 0 ? (
          <p className="font-mono text-[11px] text-ink-3">空字符串</p>
        ) : (
          state.chars.map((char, index) => (
            <div key={index} className="flex flex-col items-center">
              <div
                className={cn(
                  'flex h-9 w-7 items-center justify-center rounded-[3px] border font-mono text-[13px] transition-colors duration-[var(--dur-base)]',
                  hot.has(index)
                    ? 'border-viz-visited/60 bg-viz-visited/15 text-ink'
                    : 'border-line bg-canvas-subtle text-ink',
                )}
              >
                {char === ' ' ? '␣' : char}
              </div>
              <span className="mt-0.5 font-mono text-[9px] text-ink-3">{index}</span>
            </div>
          ))
        )}
        {state.truncated && <span className="self-center font-mono text-[11px] text-ink-3">…</span>}
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className="size-2 rounded-full bg-viz-visited" aria-hidden />
          刚刚变化
        </span>
        <span className="font-mono text-[10px] text-ink-3">空格显示为 ␣</span>
      </div>
    </div>
  )
}
