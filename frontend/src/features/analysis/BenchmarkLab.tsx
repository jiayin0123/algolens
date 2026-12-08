import { useMemo, useState } from 'react'
import { cn } from '../../lib/cn'
import { GrowthChart, type Series } from './GrowthChart'
import { useSortingBenchmark } from './useBenchmark'

const PRESETS = [
  { label: '小', sizes: [50, 100, 200, 400, 800] },
  { label: '中', sizes: [100, 200, 400, 800, 1600] },
  { label: '密集', sizes: [50, 100, 200, 400, 800, 1400, 2000] },
]

const SHAPES = [
  { id: 'random', label: '随机', hint: '最常见的输入' },
  { id: 'sorted', label: '已排序', hint: '最好情况' },
  { id: 'reversed', label: '逆序', hint: '最坏情况' },
]

const ALGORITHMS = [
  { slug: 'bubble', label: '冒泡排序', tone: 'var(--viz-swap)' },
  { slug: 'insertion', label: '插入排序', tone: 'var(--viz-compare)' },
  { slug: 'merge', label: '归并排序', tone: 'var(--accent)' },
]

/**
 * 性能对比实验。
 * 三条曲线同时跑，输入规模与形状可调——所有数字都来自后端真实执行。
 */
export function BenchmarkLab() {
  const [preset, setPreset] = useState(PRESETS[0])
  const [shape, setShape] = useState('random')

  // 三个算法各跑一次；Hook 不能放在循环里，所以写三次
  const bubble = useSortingBenchmark('bubble', preset.sizes, shape)
  const insertion = useSortingBenchmark('insertion', preset.sizes, shape)
  const merge = useSortingBenchmark('merge', preset.sizes, shape)

  const runs = { bubble, insertion, merge }
  const loading = Object.values(runs).some((run) => run.loading)
  const failed = Object.values(runs).find((run) => run.error)?.error ?? null

  const series: Series[] = useMemo(
    () =>
      ALGORITHMS.filter((algorithm) => runs[algorithm.slug as keyof typeof runs].data).map(
        (algorithm) => {
          const data = runs[algorithm.slug as keyof typeof runs].data!
          return {
            label: `${data.label} ${data.growth}`,
            tone: algorithm.tone,
            points: data.points.map((point) => ({ n: point.n, value: point.operations })),
          }
        },
      ),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [bubble.data, insertion.data, merge.data],
  )

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 rounded-md border border-line bg-surface px-4 py-3">
        <div className="flex items-center gap-1.5">
          <span className="text-[11px] text-ink-3">规模</span>
          {PRESETS.map((item) => (
            <button
              key={item.label}
              type="button"
              onClick={() => setPreset(item)}
              aria-pressed={preset.label === item.label}
              className={cn(
                'rounded-full px-2.5 py-0.5 text-[11px] transition-colors',
                preset.label === item.label
                  ? 'bg-ink text-canvas'
                  : 'text-ink-3 hover:bg-surface-hover hover:text-ink',
              )}
            >
              {item.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-[11px] text-ink-3">输入</span>
          {SHAPES.map((item) => (
            <button
              key={item.id}
              type="button"
              title={item.hint}
              onClick={() => setShape(item.id)}
              aria-pressed={shape === item.id}
              className={cn(
                'rounded-full px-2.5 py-0.5 text-[11px] transition-colors',
                shape === item.id
                  ? 'bg-ink text-canvas'
                  : 'text-ink-3 hover:bg-surface-hover hover:text-ink',
              )}
            >
              {item.label}
            </button>
          ))}
        </div>

        <span
          className={cn(
            'ml-auto font-mono text-[11px]',
            loading ? 'text-ink-3' : 'text-ink-2',
          )}
        >
          {loading ? '正在执行…' : `n = ${preset.sizes.join(' / ')}`}
        </span>
      </div>

      {failed ? (
        <div className="rounded-md border border-danger/30 bg-danger-subtle px-4 py-6 text-center">
          <p className="text-body-sm text-danger">{failed}</p>
        </div>
      ) : (
        <GrowthChart series={series} initialScale="linear" />
      )}

      {/* 关键结论：直接读数据说，不靠人看图 */}
      {series.length === 3 && (
        <div className="grid gap-3 sm:grid-cols-3">
          {(() => {
            // 以最快的那条为基准，算出"慢了多少倍"——比看曲线高低更直观
            const finals = ALGORITHMS.map((algorithm) => {
              const data = runs[algorithm.slug as keyof typeof runs].data
              if (!data) return null
              const last = data.points[data.points.length - 1]
              return { algorithm, data, last }
            }).filter(Boolean) as {
              algorithm: (typeof ALGORITHMS)[number]
              data: NonNullable<(typeof runs)[keyof typeof runs]['data']>
              last: { n: number; operations: number }
            }[]

            const baseline = Math.min(...finals.map((item) => item.last.operations))

            return finals.map(({ algorithm, data, last }) => {
              const ratio = last.operations / baseline
              return (
                <div key={algorithm.slug} className="rounded-md border border-line bg-surface p-3">
                  <div className="flex items-center gap-1.5">
                    <span
                      className="size-2 rounded-full"
                      style={{ background: algorithm.tone }}
                      aria-hidden
                    />
                    <span className="text-[12px] text-ink">{data.label}</span>
                  </div>
                  <p className="mt-2 font-mono text-[11px] text-ink-3">n={last.n} 时</p>
                  <p className="tabular font-mono text-[17px] text-ink">
                    {last.operations.toLocaleString()}
                    <span className="ml-1 text-[11px] text-ink-3">次操作</span>
                  </p>
                  <p className="mt-1 flex items-baseline gap-1.5">
                    <span className="font-mono text-[11px] text-ink-2">{data.growth}</span>
                    {ratio > 1.05 && (
                      <span className="rounded-full bg-danger-subtle px-1.5 py-0.5 font-mono text-[10px] text-danger-ink">
                        慢 {ratio < 10 ? ratio.toFixed(1) : Math.round(ratio)}×
                      </span>
                    )}
                    {ratio <= 1.05 && (
                      <span className="rounded-full bg-success-subtle px-1.5 py-0.5 font-mono text-[10px] text-success-ink">
                        最快
                      </span>
                    )}
                  </p>
                </div>
              )
            })
          })()}
        </div>
      )}

      <p className="text-[11.5px] leading-relaxed text-ink-3">
        纵轴是**操作次数**，不是墙上时间。同一份代码在不同机器上的耗时能差好几倍，
        但操作次数是确定的——同样的输入永远得到同样的数字。双对数坐标下，
        n² 和 n log n 会变成斜率不同的直线，斜率就是增长阶。
      </p>
    </div>
  )
}