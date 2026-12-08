import { cn } from '../../lib/cn'
import { colorOf, type GanttSlice } from '../../types/scheduling'

interface GanttChartProps {
  slices: GanttSlice[]
  pids: string[]
  /** 当前时刻；不传就不画时间游标 */
  time?: number
  /** 高亮某个进程的片段（当前正在运行的） */
  active?: string | null
  height?: number
  label?: string
  /** 紧凑模式：对比视图里一行只占 40px */
  compact?: boolean
  /** 固定横轴跨度。传入最终 makespan，单步时色块才会"原地长出来"而不是整体重排 */
  scaleTo?: number
}

/**
 * 甘特图：调度模块的主视觉。
 *
 * 横轴是时间，每个进程一个颜色，块的宽度就是它实际占用 CPU 的时长。
 * 这比表格直观得多——"谁占了多久、什么时候被打断"一眼能看出来。
 */
export function GanttChart({
  slices,
  pids,
  time,
  active,
  height = 64,
  label,
  compact = false,
  scaleTo,
}: GanttChartProps) {
  const makespan = Math.max(
    scaleTo ?? 0,
    slices.reduce((max, slice) => Math.max(max, slice.end), 0),
    time ?? 0,
    1,
  )

  // 刻度：总跨度大时每隔若干单位标一次，避免挤成一团
  const step = makespan <= 12 ? 1 : makespan <= 30 ? 2 : Math.ceil(makespan / 12)
  const ticks: number[] = []
  for (let value = 0; value <= makespan; value += step) ticks.push(value)
  if (ticks[ticks.length - 1] !== makespan) ticks.push(makespan)

  return (
    <div className="w-full">
      {label && (
        <div className="mb-1 flex items-baseline justify-between">
          <span className="text-[11.5px] text-ink-2">{label}</span>
          <span className="font-mono text-[10.5px] text-ink-3">makespan {makespan}</span>
        </div>
      )}

      <div className="relative" style={{ height }}>
        {/* 背景刻度线 */}
        <div className="absolute inset-0" aria-hidden>
          {ticks.map((tick) => (
            <span
              key={tick}
              className="absolute top-0 bottom-0 w-px bg-line"
              style={{ left: `${(tick / makespan) * 100}%` }}
            />
          ))}
        </div>

        {/* 时间片 */}
        <div className="absolute inset-0 overflow-hidden rounded-sm border border-line bg-canvas-subtle/40">
          {slices.map((slice, index) => {
            const left = (slice.start / makespan) * 100
            const width = ((slice.end - slice.start) / makespan) * 100
            const color = colorOf(slice.pid, pids)
            const dim = active !== undefined && active !== null && active !== slice.pid

            return (
              <div
                key={`${slice.pid}-${slice.start}-${index}`}
                data-gantt-slice
                data-pid={slice.pid}
                className={cn(
                  'absolute inset-y-0 flex items-center justify-center overflow-hidden border-l-2 transition-opacity duration-[var(--dur-base)]',
                  dim ? 'opacity-45' : 'opacity-100',
                )}
                style={{
                  left: `${left}%`,
                  width: `${width}%`,
                  borderLeftColor: color,
                  backgroundColor: `color-mix(in srgb, ${color} 15%, transparent)`,
                }}
                title={`${slice.pid} · ${slice.start}–${slice.end}`}
              >
                {/* 文字用中性色：进程色当小字只有 3.19:1，达不到 4.5。
                    身份靠左侧色条和底色表达，不靠文字颜色。 */}
                <span className="truncate px-1 font-mono text-[11px] font-medium text-ink">
                  {slice.pid}
                </span>
              </div>
            )
          })}
        </div>

        {/* 当前时刻游标 */}
        {typeof time === 'number' && time <= makespan && (
          <div
            data-gantt-cursor
            className="pointer-events-none absolute top-0 bottom-0 w-[2px] bg-ink"
            style={{ left: `${(time / makespan) * 100}%` }}
            aria-hidden
          />
        )}
      </div>

      {/* 时间刻度 */}
      {!compact && (
        <div className="relative mt-1 h-4">
          {ticks.map((tick) => (
            <span
              key={tick}
              className="absolute -translate-x-1/2 font-mono text-[9.5px] text-ink-3"
              style={{ left: `${(tick / makespan) * 100}%` }}
            >
              {tick}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}