import { useMemo } from 'react'
import type { ComplexityCurve } from '../algorithms/content/types'
import { cn } from '../../lib/cn'

interface CurveDef {
  id: ComplexityCurve
  label: string
  value: (n: number) => number
  /** 用 CSS 变量写，保证两套主题各自生效 */
  tone: string
}

const CURVES: CurveDef[] = [
  { id: '1', label: 'O(1)', value: () => 1, tone: 'var(--viz-sorted)' },
  { id: 'log n', label: 'O(log n)', value: (n) => Math.log2(n) + 1, tone: 'var(--viz-visited)' },
  { id: 'n', label: 'O(n)', value: (n) => n, tone: 'var(--viz-compare)' },
  { id: 'n log n', label: 'O(n log n)', value: (n) => n * (Math.log2(n) + 1), tone: 'var(--accent)' },
  { id: 'n2', label: 'O(n²)', value: (n) => n * n, tone: 'var(--viz-swap)' },
]

const MAX_N = 64
const WIDTH = 340
const HEIGHT = 168
const PAD_L = 8
const PAD_R = 8
const PAD_T = 12
const PAD_B = 26

/** 纵轴取对数：否则 n² 会把其它四条全压扁到底边 */
const LOG_MAX = Math.log10(MAX_N * MAX_N)

const plotW = WIDTH - PAD_L - PAD_R
const plotH = HEIGHT - PAD_T - PAD_B

const xOf = (n: number) => PAD_L + ((n - 1) / (MAX_N - 1)) * plotW
const yOf = (v: number) => PAD_T + plotH - (Math.log10(Math.max(v, 1)) / LOG_MAX) * plotH

/**
 * 复杂度曲线。当前算法那条加粗并带标注，其余作为参照。
 * 纯 SVG 手绘——为 5 条线引一个图表库不划算（见 ARCHITECTURE §2）。
 */
export function ComplexityChart({ highlight }: { highlight: ComplexityCurve }) {
  const paths = useMemo(
    () =>
      CURVES.map((curve) => {
        const points: string[] = []
        for (let n = 1; n <= MAX_N; n += 1) {
          points.push(`${xOf(n).toFixed(1)},${yOf(curve.value(n)).toFixed(1)}`)
        }
        return { ...curve, d: `M${points.join('L')}` }
      }),
    [],
  )

  const active = CURVES.find((curve) => curve.id === highlight)

  return (
    <div className="rounded-md border border-line bg-surface p-4">
      <div className="flex items-baseline justify-between">
        <p className="text-[12px] text-ink-2">增长曲线</p>
        <p className="font-mono text-[11px] text-ink-3">n ≤ {MAX_N} · 纵轴取对数</p>
      </div>

      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        className="mt-2 w-full"
        role="img"
        aria-label={`复杂度增长曲线，当前算法为 ${active?.label ?? ''}`}
      >
        {/* 横向参考线：10 的整数次幂 */}
        {[0, 1, 2, 3].map((power) => {
          const value = Math.pow(10, power)
          const y = yOf(value)
          return (
            <g key={power}>
              <line
                x1={PAD_L}
                x2={WIDTH - PAD_R}
                y1={y}
                y2={y}
                stroke="var(--border)"
                strokeWidth="1"
              />
              <text
                x={PAD_L}
                y={y - 3}
                fill="var(--text-secondary)"
                fontSize="8"
                fontFamily="var(--font-mono)"
              >
                {value}
              </text>
            </g>
          )
        })}

        {/* 曲线：先画非当前的，再画当前的，保证压在上层 */}
        {paths
          .filter((curve) => curve.id !== highlight)
          .map((curve) => (
            <path
              key={curve.id}
              d={curve.d}
              fill="none"
              stroke={curve.tone}
              strokeWidth="1.25"
              strokeOpacity="0.3"
              strokeLinecap="round"
            />
          ))}

        {paths
          .filter((curve) => curve.id === highlight)
          .map((curve) => (
            <path
              key={curve.id}
              d={curve.d}
              fill="none"
              stroke={curve.tone}
              strokeWidth="2"
              strokeLinecap="round"
            />
          ))}

        {/* 横轴 */}
        <line
          x1={PAD_L}
          x2={WIDTH - PAD_R}
          y1={HEIGHT - PAD_B}
          y2={HEIGHT - PAD_B}
          stroke="var(--border-strong)"
          strokeWidth="1"
        />
        {[1, 16, 32, 48, 64].map((n) => (
          <text
            key={n}
            x={xOf(n)}
            y={HEIGHT - PAD_B + 12}
            fill="var(--text-secondary)"
            fontSize="8"
            fontFamily="var(--font-mono)"
            textAnchor="middle"
          >
            {n}
          </text>
        ))}
      </svg>

      <ul className="mt-1 flex flex-wrap gap-x-3 gap-y-1.5">
        {CURVES.map((curve) => {
          const isActive = curve.id === highlight
          return (
            <li
              key={curve.id}
              className={cn(
                'flex items-center gap-1.5 font-mono text-[10.5px]',
                isActive ? 'text-ink' : 'text-ink-3',
              )}
            >
              <span
                className="h-[2px] w-3 rounded-full"
                style={{ background: curve.tone, opacity: isActive ? 1 : 0.4 }}
                aria-hidden
              />
              {curve.label}
            </li>
          )
        })}
      </ul>
    </div>
  )
}