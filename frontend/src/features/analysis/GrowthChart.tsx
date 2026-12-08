import { useMemo, useState } from 'react'
import { cn } from '../../lib/cn'

export interface Series {
  label: string
  /** 每个点：(x 轴规模, y 轴数值) */
  points: { n: number; value: number }[]
  tone: string
  dashed?: boolean
}

type Scale = 'linear' | 'log'

const W = 580
const H = 280
const PAD = { top: 18, right: 20, bottom: 38, left: 64 }

const plotW = W - PAD.left - PAD.right
const plotH = H - PAD.top - PAD.bottom

function formatNumber(value: number): string {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(value >= 10_000_000 ? 0 : 1)}M`
  if (value >= 1000) return `${(value / 1000).toFixed(value >= 10_000 ? 0 : 1)}k`
  return String(Math.round(value))
}

/** 线性轴的"好看刻度"：1/2/5 × 10^k */
function niceTicks(max: number, count = 5): number[] {
  if (max <= 0) return [0]
  const rough = max / count
  const magnitude = Math.pow(10, Math.floor(Math.log10(rough)))
  const normalized = rough / magnitude
  const step = (normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10) * magnitude

  const ticks: number[] = []
  for (let value = 0; value <= max * 1.0001; value += step) ticks.push(value)
  return ticks
}

function logTicks(min: number, max: number): number[] {
  const ticks: number[] = []
  for (let e = Math.floor(Math.log10(min)); e <= Math.ceil(Math.log10(max)); e += 1) {
    const value = Math.pow(10, e)
    if (value >= min * 0.99 && value <= max * 1.01) ticks.push(value)
  }
  return ticks
}

/**
 * 增长曲线图。
 *
 * 两种坐标各有各的用处，所以都提供：
 * - **线性**：n² 会明显"起飞"，和别的曲线拉开巨大差距——最直观地表达"这个算法不能用在稍大的数据上"。
 * - **对数**：所有曲线都能看清，幂函数变成直线，斜率就是增长阶——用来讲"为什么是 n² 而不是 n³"。
 *
 * 默认给线性：大多数人第一眼要的是"差多少"，不是"斜率是多少"。
 */
export function GrowthChart({
  series,
  xLabel = '数据规模 n',
  yLabel = '操作次数',
  initialScale = 'linear',
  height = 280,
}: {
  series: Series[]
  xLabel?: string
  yLabel?: string
  initialScale?: Scale
  height?: number
}) {
  const [scale, setScale] = useState<Scale>(initialScale)

  const geometry = useMemo(() => {
    const allPoints = series.flatMap((s) => s.points)
    if (allPoints.length === 0) return null

    const xs = allPoints.map((p) => p.n)
    const ys = allPoints.map((p) => Math.max(p.value, 0))
    const minX = Math.min(...xs)
    const maxX = Math.max(...xs)
    const maxY = Math.max(...ys, 1)

    if (scale === 'log') {
      const minY = Math.max(Math.min(...ys.filter((v) => v > 0)), 1)
      const spanX = Math.log10(maxX) - Math.log10(Math.max(minX, 2)) || 1
      const spanY = Math.log10(maxY) - Math.log10(minY) || 1
      return {
        xOf: (n: number) =>
          PAD.left + ((Math.log10(Math.max(n, 2)) - Math.log10(Math.max(minX, 2))) / spanX) * plotW,
        yOf: (v: number) => PAD.top + plotH - ((Math.log10(Math.max(v, 1)) - Math.log10(minY)) / spanY) * plotH,
        yTicks: logTicks(minY, maxY),
        xTicks: logTicks(Math.max(minX, 2), maxX),
      }
    }

    const yTicks = niceTicks(maxY)
    const top = yTicks[yTicks.length - 1] || maxY
    return {
      xOf: (n: number) => PAD.left + ((n - minX) / (maxX - minX || 1)) * plotW,
      yOf: (v: number) => PAD.top + plotH - (v / top) * plotH,
      yTicks,
      // 线性轴只标首尾和中点，避免刻度挤在一起
      xTicks: [minX, Math.round((minX + maxX) / 2), maxX],
    }
  }, [series, scale])

  if (!geometry) {
    return (
      <div
        className="flex items-center justify-center rounded-md border border-dashed border-line text-body-sm text-ink-3"
        style={{ height }}
      >
        暂无数据
      </div>
    )
  }

  const { xOf, yOf, yTicks, xTicks } = geometry

  return (
    <div className="rounded-md border border-line bg-surface p-4">
      <div className="mb-2 flex items-center justify-between">
        <p className="text-[11.5px] text-ink-3">
          {scale === 'linear' ? '线性坐标：看清楚差多少' : '对数坐标：看清楚增长阶'}
        </p>
        <div className="flex items-center rounded-sm bg-canvas-subtle p-0.5" role="group" aria-label="坐标类型">
          {(['linear', 'log'] as Scale[]).map((mode) => (
            <button
              key={mode}
              type="button"
              onClick={() => setScale(mode)}
              aria-pressed={scale === mode}
              className={cn(
                'rounded-[4px] px-2 py-0.5 font-mono text-[11px] transition-colors',
                scale === mode ? 'bg-surface text-ink shadow-soft' : 'text-ink-3 hover:text-ink',
              )}
            >
              {mode === 'linear' ? '线性' : '对数'}
            </button>
          ))}
        </div>
      </div>

      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="w-full"
        role="img"
        aria-label={`${yLabel}随${xLabel}变化的${scale === 'linear' ? '线性' : '对数'}坐标图`}
      >
        {/* 横向网格 */}
        {yTicks.map((tick) => {
          const y = yOf(tick)
          return (
            <g key={`y${tick}`}>
              <line
                x1={PAD.left}
                x2={W - PAD.right}
                y1={y}
                y2={y}
                stroke="var(--border)"
                strokeWidth="1"
              />
              <text
                x={PAD.left - 8}
                y={y}
                textAnchor="end"
                dominantBaseline="central"
                fill="var(--text-tertiary)"
                fontSize="10"
                fontFamily="var(--font-mono)"
              >
                {formatNumber(tick)}
              </text>
            </g>
          )
        })}

        {/* 纵向网格 + 横轴标签 */}
        {xTicks.map((tick) => {
          const x = xOf(tick)
          return (
            <g key={`x${tick}`}>
              <line
                x1={x}
                x2={x}
                y1={PAD.top}
                y2={H - PAD.bottom}
                stroke="var(--border)"
                strokeWidth="1"
              />
              <text
                x={x}
                y={H - PAD.bottom + 15}
                textAnchor="middle"
                fill="var(--text-tertiary)"
                fontSize="10"
                fontFamily="var(--font-mono)"
              >
                {formatNumber(tick)}
              </text>
            </g>
          )
        })}

        {/* 曲线 */}
        {series.map((s) => {
          const sorted = [...s.points].sort((a, b) => a.n - b.n)
          const path = sorted
            .map(
              (p, index) =>
                `${index === 0 ? 'M' : 'L'}${xOf(p.n).toFixed(1)},${yOf(Math.max(p.value, 0)).toFixed(1)}`,
            )
            .join('')

          return (
            <g key={s.label}>
              <path
                d={path}
                fill="none"
                stroke={s.tone}
                strokeWidth="2.25"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray={s.dashed ? '6 4' : undefined}
              />
              {sorted.map((p) => (
                <circle
                  key={`${s.label}-${p.n}`}
                  cx={xOf(p.n)}
                  cy={yOf(Math.max(p.value, 0))}
                  r="3.2"
                  fill={s.tone}
                />
              ))}
            </g>
          )
        })}

        <text
          x={PAD.left + plotW / 2}
          y={H - 3}
          textAnchor="middle"
          fill="var(--text-tertiary)"
          fontSize="10"
        >
          {xLabel}
        </text>
        <text
          x={13}
          y={PAD.top + plotH / 2}
          textAnchor="middle"
          fill="var(--text-tertiary)"
          fontSize="10"
          transform={`rotate(-90 13 ${PAD.top + plotH / 2})`}
        >
          {yLabel}
        </text>
      </svg>

      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1.5">
        {series.map((s) => (
          <span key={s.label} className="flex items-center gap-1.5 font-mono text-[11px] text-ink-2">
            <span
              className="h-[2.5px] w-4 rounded-full"
              style={{
                background: s.dashed
                  ? `repeating-linear-gradient(90deg, ${s.tone} 0 4px, transparent 4px 7px)`
                  : s.tone,
              }}
              aria-hidden
            />
            {s.label}
          </span>
        ))}
      </div>
    </div>
  )
}