import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { GanttChart } from '../features/scheduling/GanttChart'
import { ProcessThreadCompare } from '../features/scheduling/ProcessThreadCompare'
import { ProcessTableInput } from '../features/scheduling/ProcessTableInput'
import { useScheduleCompare, useSchedulingAlgorithms } from '../features/scheduling/useSchedule'
import { cn } from '../lib/cn'
import type { ProcessSpec } from '../types/scheduling'

const DEFAULT_PROCESSES: ProcessSpec[] = [
  { pid: 'P1', arrival: 0, burst: 7, priority: 3 },
  { pid: 'P2', arrival: 0, burst: 4, priority: 1 },
  { pid: 'P3', arrival: 0, burst: 1, priority: 2 },
]

export function SchedulingPage() {
  const [processes, setProcesses] = useState<ProcessSpec[]>(DEFAULT_PROCESSES)
  const [quantum, setQuantum] = useState(2)

  const algorithms = useSchedulingAlgorithms()
  const { data: comparison, error, loading } = useScheduleCompare(processes, quantum, true)

  const pids = processes.map((p) => p.pid)

  // 找出平均等待时间最短的那个，作为"最优"标记
  const best = useMemo(() => {
    if (!comparison?.entries.length) return null
    return comparison.entries.reduce((a, b) => (a.metrics.avg_wait <= b.metrics.avg_wait ? a : b)).slug
  }, [comparison])

  return (
    <main className="container-page pb-24">
      <header className="max-w-[44em] pt-14">
        <p className="text-label uppercase text-ink-3">进程管理</p>
        <h1 className="mt-3 text-display-2 text-ink">
          进程怎么排队<span className="text-accent">，</span>线程怎么卡死
        </h1>
        <p className="mt-5 text-body-lg text-ink-2">
          三块内容：先分清进程和线程，再看 CPU 怎么在多个进程之间分配时间，
          最后看多个线程抢同一批资源时为什么会互相锁死。
          后两块都能单步回放，每一步的状态都看得见。
        </p>
      </header>

      {/* 子板块的入口：这是"目录"，不是内容 */}
      <nav aria-label="板块" className="mt-9 flex flex-wrap gap-3">
        {[
          { to: '#concepts', label: '进程与线程', hint: '资源分配单位 vs 调度单位' },
          { to: '#scheduling', label: '调度算法', hint: 'FCFS / SJF / 优先级 / 时间片轮转' },
          { to: '#deadlock', label: '进程同步 · 死锁', hint: '交叉加锁 vs 统一加锁顺序' },
        ].map((item) => (
          <a
            key={item.label}
            href={item.to}
            className="group flex flex-col rounded-md border border-line bg-surface px-4 py-2.5 transition-[border-color,box-shadow] hover:border-line-strong hover:shadow-soft"
          >
            <span className="flex items-center gap-1.5 text-[13px] font-medium text-ink">
              {item.label}
              <span
                className="text-[11px] text-ink-3 transition-transform group-hover:translate-y-0.5"
                aria-hidden
              >
                ↓
              </span>
            </span>
            <span className="mt-0.5 font-mono text-[10.5px] text-ink-3">{item.hint}</span>
          </a>
        ))}
      </nav>

      {/* ── 子板块一：进程与线程 ─────────────────────────── */}
      <section id="concepts" className="mt-14 scroll-mt-24">
        <div className="flex items-baseline gap-3 border-b border-line pb-3">
          <h2 className="text-h1 text-ink">进程与线程</h2>
          <span className="font-mono text-data text-ink-3">Process &amp; Thread</span>
        </div>
        <p className="mt-4 max-w-[42em] text-body text-ink-2">
          这一节不跑模拟，只是先把这个板块的建模单位说清楚——
          因为下面两个实验，一个用进程、一个用线程。
        </p>
        <div className="mt-6">
          <ProcessThreadCompare />
        </div>
      </section>

      {/* ── 子板块二：调度算法 ───────────────────────────── */}
      <section id="scheduling" className="mt-14 scroll-mt-24">
        <div className="flex items-baseline gap-3 border-b border-line pb-3">
          <h2 className="text-h1 text-ink">调度算法</h2>
          <span className="font-mono text-data text-ink-3">CPU Scheduling</span>
        </div>
        <p className="mt-4 max-w-[38em] text-body text-ink-2">
          进程什么时候到达、要跑多久，决定了该用哪种调度策略。下面这组输入会在四种算法下
          给出四种不同的时间轴——可以直接比较平均等待时间。
        </p>
      </section>

      <div className="mt-6 grid max-w-[560px]">
        <ProcessTableInput
          processes={processes}
          quantum={quantum}
          onChange={(next) => {
            setProcesses(next.processes)
            setQuantum(next.quantum)
          }}
        />
      </div>

      {/* 对比视图：这是本模块的核心产出 */}
      <section className="mt-10">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="text-h2 text-ink">横向对比</h2>
          <span className="font-mono text-data text-ink-3">
            {loading ? '正在模拟…' : `时间片 ${quantum} · 4 种算法`}
          </span>
        </div>

        {error ? (
          <p className="mt-4 rounded-md border border-danger/30 bg-danger-subtle px-4 py-6 text-center text-body-sm text-danger-ink">
            {error}
          </p>
        ) : (
          <div className="mt-3 divide-y divide-line rounded-md border border-line bg-surface">
            {(comparison?.entries ?? []).map((entry) => {
              const isBest = entry.slug === best
              return (
                <div key={entry.slug} className="px-4 py-3.5">
                  <div className="flex flex-wrap items-baseline justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Link
                        to={`/scheduling/${entry.slug}`}
                        className="text-[13px] font-medium text-ink transition-colors hover:text-accent"
                      >
                        {entry.label}
                      </Link>
                      {isBest && (
                        <span className="rounded-full bg-success-subtle px-1.5 py-0.5 font-mono text-[10px] text-success-ink">
                          等待最短
                        </span>
                      )}
                    </div>
                    <div className="flex items-baseline gap-4 font-mono text-[11px]">
                      <span className="text-ink-3">
                        平均等待{' '}
                        <span className={cn('text-[13px]', isBest ? 'text-success-ink' : 'text-ink')}>
                          {entry.metrics.avg_wait}
                        </span>
                      </span>
                      <span className="text-ink-3">
                        平均周转 <span className="text-[13px] text-ink">{entry.metrics.avg_turnaround}</span>
                      </span>
                      <span className="hidden text-ink-3 sm:inline">
                        利用率 {(entry.metrics.cpu_utilization * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>

                  <div className="mt-2">
                    <GanttChart
                      slices={entry.gantt}
                      pids={pids}
                      scaleTo={entry.metrics.makespan}
                      height={40}
                      compact
                    />
                  </div>
                </div>
              )
            })}
          </div>
        )}

        <p className="mt-3 text-[11.5px] text-ink-3">
          时间轴长度不同的原因是总跨度（makespan）不同——同样的工作量，排队方式会让总时间差出好几个单位。
        </p>
      </section>

      {/* 算法入口 */}
      <section className="mt-16 border-t border-line pt-12">
        <h2 className="text-h2 text-ink">逐个看执行过程</h2>
        <div className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {(algorithms ?? []).map((item) => (
            <Link
              key={item.slug}
              to={`/scheduling/${item.slug}`}
              className="group flex flex-col rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
            >
              <div className="flex items-start justify-between gap-2">
                <h3 className="text-h3 text-ink">{item.label}</h3>
                <span
                  className={cn(
                    'rounded-full px-1.5 py-0.5 font-mono text-[10px]',
                    // 用 warning-ink 而不是 viz-compare：后者当 10px 小字只有 3.19:1
                    item.preemptive
                      ? 'bg-warning-subtle text-warning-ink'
                      : 'bg-canvas-subtle text-ink-3',
                  )}
                >
                  {item.preemptive ? '可抢占' : '不可抢占'}
                </span>
              </div>
              <p className="mt-2 min-h-[3.6em] text-body-sm text-ink-2">{item.description}</p>
              <span className="mt-3 flex items-center gap-1 border-t border-line pt-3 text-[11px] text-ink">
                单步查看
                <ArrowRight size={12} className="transition-transform group-hover:translate-x-0.5" />
              </span>
            </Link>
          ))}
        </div>
      </section>
    {/* ── 子板块三：进程同步 · 死锁 ─────────────────────── */}
      <section id="deadlock" className="mt-20 scroll-mt-24 border-t border-line pt-12">
        <div className="flex items-baseline gap-3">
          <h2 className="text-h1 text-ink">进程同步 · 死锁</h2>
          <span className="font-mono text-data text-ink-3">Synchronisation</span>
        </div>
        <p className="mt-4 max-w-[38em] text-body text-ink-2">
          调度解决的是"谁先用 CPU"，同步解决的是"谁能先拿资源"。
          两个线程各持一把锁、各等对方那把，等待关系一成环就再也解不开。
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          {[
            {
              slug: 'classic',
              title: '交叉加锁导致死锁',
              summary: 'T1 先拿 A 再拿 B，T2 先拿 B 再拿 A。两人各持一把、各等对方那把——环形成，谁也无法推进。',
              outcome: 'deadlock' as const,
            },
            {
              slug: 'ordered',
              title: '统一加锁顺序',
              summary: '两个线程都按 A → B 的顺序申请。第一个人会顺利拿完两把，另一个只在边上等——不会成环。',
              outcome: 'safe' as const,
            },
          ].map((demo) => (
            <Link
              key={demo.slug}
              to={`/deadlock/${demo.slug}`}
              className="group flex flex-col rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
            >
              <div className="flex items-start justify-between gap-2">
                <h3 className="text-h3 text-ink">{demo.title}</h3>
                <span
                  className={cn(
                    'rounded-full px-1.5 py-0.5 font-mono text-[10px]',
                    demo.outcome === 'deadlock'
                      ? 'bg-danger-subtle text-danger-ink'
                      : 'bg-success-subtle text-success-ink',
                  )}
                >
                  {demo.outcome === 'deadlock' ? '死锁' : '安全'}
                </span>
              </div>
              <p className="mt-2 min-h-[3.6em] text-body-sm text-ink-2">{demo.summary}</p>
              <span className="mt-3 flex items-center gap-1 border-t border-line pt-3 text-[11px] text-ink">
                单步查看
                <ArrowRight size={12} className="transition-transform group-hover:translate-x-0.5" />
              </span>
            </Link>
          ))}
        </div>
      </section>
    </main>
  )
}