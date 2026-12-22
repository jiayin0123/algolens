import { useEffect, useMemo, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { FromAlgorithmBanner, RelatedAlgorithms } from '../features/algorithms/AlgorithmLinks'
import { GanttChart } from '../features/scheduling/GanttChart'
import { ProcessBoard } from '../features/scheduling/ProcessBoard'
import { ProcessTableInput } from '../features/scheduling/ProcessTableInput'
import { useScheduleRun, useSchedulingAlgorithms } from '../features/scheduling/useSchedule'
import { PlaybackBar } from '../features/player/PlaybackBar'
import { usePlayer } from '../features/player/usePlayer'
import { cn } from '../lib/cn'
import { OS_EVENT_LABEL, type ProcessSpec } from '../types/scheduling'

const DEFAULT_PROCESSES: ProcessSpec[] = [
  { pid: 'P1', arrival: 0, burst: 7, priority: 3 },
  { pid: 'P2', arrival: 0, burst: 4, priority: 1 },
  { pid: 'P3', arrival: 0, burst: 1, priority: 2 },
]

const EVENT_TONE: Record<string, string> = {
  admit: 'bg-viz-visited/15 text-viz-visited',
  dispatch: 'bg-accent-subtle text-accent',
  preempt: 'bg-viz-compare/15 text-viz-compare',
  complete: 'bg-viz-sorted/15 text-viz-sorted',
  idle: 'bg-canvas-subtle text-ink-2',
  done: 'bg-canvas-subtle text-ink-2',
}

export function ScheduleDetailPage() {
  const { algo = 'fcfs' } = useParams()
  const [searchParams] = useSearchParams()
  const [processes, setProcesses] = useState<ProcessSpec[]>(DEFAULT_PROCESSES)
  const [quantum, setQuantum] = useState(2)

  const algorithms = useSchedulingAlgorithms()
  const meta = algorithms?.find((item) => item.slug === algo)

  const { data: run, error, loading } = useScheduleRun(algo, processes, quantum)

  const steps = useMemo(() => run?.steps ?? [], [run])
  const player = usePlayer(steps.length, run)
  const cursor = Math.min(player.cursor, Math.max(steps.length - 1, 0))
  const step = steps[cursor]

  const pids = processes.map((p) => p.pid)

  // 和其它详情页保持一致的键盘操作
  const { toggle, next, prev, first, last } = player
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null
      if (target?.closest('input, textarea, select, button, a, [contenteditable="true"]')) return

      switch (event.key) {
        case ' ':
          event.preventDefault()
          toggle()
          break
        case 'ArrowRight':
          event.preventDefault()
          next()
          break
        case 'ArrowLeft':
          event.preventDefault()
          prev()
          break
        case 'Home':
          event.preventDefault()
          first()
          break
        case 'End':
          event.preventDefault()
          last()
          break
        default:
          break
      }
    }

    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [toggle, next, prev, first, last])

  return (
    <main className="container-page pb-24">
      <nav aria-label="面包屑" className="flex items-center gap-2 pt-8 text-body-sm text-ink-3">
        <Link to="/scheduling" className="transition-colors hover:text-ink">
          进程管理
        </Link>
        <span aria-hidden>/</span>
        <Link to="/scheduling#scheduling" className="transition-colors hover:text-ink">
          调度算法
        </Link>
        <span aria-hidden>/</span>
        <span className="text-ink-2">{meta?.label ?? algo}</span>
      </nav>

      <header className="mt-6 max-w-[54em]">
        <div className="flex flex-wrap items-baseline gap-3">
          <h1 className="text-display-2 text-ink">{meta?.label ?? algo}</h1>
          {meta && (
            <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
              {meta.preemptive ? '可抢占' : '不可抢占'}
            </span>
          )}
        </div>
        {meta && <p className="mt-5 max-w-[36em] text-body-lg text-ink-2">{meta.description}</p>}
      </header>

      <FromAlgorithmBanner slug={searchParams.get('from')} />

      {/* 算法切换 */}
      <div className="mt-7 flex flex-wrap items-center gap-1.5">
        {(algorithms ?? []).map((item) => (
          <Link
            key={item.slug}
            to={`/scheduling/${item.slug}`}
            className={cn(
              'rounded-full px-3 py-1 text-[12px] transition-colors',
              item.slug === algo
                ? 'bg-ink text-canvas'
                : 'text-ink-2 hover:bg-surface-hover hover:text-ink',
            )}
          >
            {item.label}
          </Link>
        ))}
        <Link
          to="/scheduling"
          className="ml-1 rounded-full px-3 py-1 text-[12px] text-ink-3 transition-colors hover:text-ink"
        >
          去对比 →
        </Link>
      </div>

      <div className="mt-8 grid items-stretch gap-6 lg:min-h-[620px] lg:grid-cols-[minmax(0,1fr)_380px]">
        <div className="space-y-3 lg:sticky lg:top-[84px] lg:self-start">
          {run && step ? (
            <>
              <div className="rounded-lg border border-line bg-surface p-4 shadow-panel">
                <GanttChart
                  slices={step.state.gantt}
                  pids={pids}
                  time={step.state.time}
                  active={step.state.cpu}
                  scaleTo={run.metrics.makespan}
                  label={`时间轴 · ${meta?.label ?? algo}`}
                  height={72}
                />
              </div>

              <ProcessBoard state={step.state} />

              <PlaybackBar
                cursor={cursor}
                total={player.total}
                playing={player.playing}
                speed={player.speed}
                duration={player.duration}
                onToggle={player.toggle}
                onPrev={player.prev}
                onNext={player.next}
                onReset={player.first}
                onJump={player.jump}
                onSpeed={player.setSpeed}
              />
            </>
          ) : (
            <div className="flex min-h-[380px] items-center justify-center rounded-lg border border-line bg-surface text-body-sm text-ink-3">
              {error ?? (loading ? '正在模拟…' : '暂无数据')}
            </div>
          )}

          <ProcessTableInput
            processes={processes}
            quantum={quantum}
            onChange={(next) => {
              setProcesses(next.processes)
              setQuantum(next.quantum)
            }}
          />
          <p className="px-1 font-mono text-[11px] text-ink-3">
            空格 播放 · ← → 单步 · Home/End 首尾
          </p>
        </div>

        <div className="flex min-h-0 flex-col gap-3 lg:[contain:size]">
          {run && step ? (
            <>
              <StepCard
                stepNumber={step.step}
                total={run.total_steps}
                event={step.event}
                description={step.description}
              />
              <MetricsCard metrics={run.metrics} />
              {run.truncated && (
                <p className="rounded-sm bg-warning-subtle px-3 py-2 text-[11px] text-warning">
                  步骤过多已截断，请减少进程数或执行时间。
                </p>
              )}
            </>
          ) : (
            <div className="h-[380px] rounded-md border border-line bg-surface-sunken" aria-hidden />
          )}
        </div>
      </div>

      {/* 讲解 */}
      {meta && (
        <section className="mt-16 grid max-w-[1200px] gap-10 border-t border-line pt-12 lg:grid-cols-[200px_1fr]">
          <div>
            <p className="text-label uppercase text-ink-3">特点</p>
            <h2 className="mt-3 text-h2 text-ink">它的取舍</h2>
          </div>
          <div className="space-y-6">
            <p className="max-w-[38em] text-body-lg text-ink-2">{meta.hint}</p>
            <div className="flex flex-wrap gap-2">
              <Link
                to="/scheduling"
                className="inline-flex items-center gap-2 rounded-sm border border-line bg-surface px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
              >
                <ArrowLeft size={14} /> 和另外三种对比
              </Link>
            </div>
          </div>
        </section>
      )}

      <RelatedAlgorithms to={`/scheduling/${algo}`} />
    </main>
  )
}

function StepCard({
  stepNumber,
  total,
  event,
  description,
}: {
  stepNumber: number
  total: number
  event: keyof typeof OS_EVENT_LABEL
  description: string
}) {
  return (
    <div className="overflow-hidden rounded-md border border-line bg-surface">
      <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="text-body-sm font-medium text-ink">第 {stepNumber} 步</span>
          <span
            className={cn(
              'rounded-full px-2 py-0.5 font-mono text-[11px]',
              EVENT_TONE[event] ?? 'bg-canvas-subtle text-ink-2',
            )}
          >
            {OS_EVENT_LABEL[event]}
          </span>
        </div>
        <span className="tabular font-mono text-data text-ink-3">共 {total} 步</span>
      </div>
      <p className="px-4 py-4 text-body text-ink">{description}</p>
    </div>
  )
}

function MetricsCard({ metrics }: { metrics: import('../types/scheduling').ScheduleMetrics }) {
  const rows = [
    ['平均等待', metrics.avg_wait],
    ['平均周转', metrics.avg_turnaround],
    ['平均响应', metrics.avg_response],
  ] as const

  return (
    <div className="rounded-md border border-line bg-surface">
      <div className="border-b border-line px-4 py-2.5">
        <span className="text-body-sm font-medium text-ink">最终指标</span>
      </div>

      <div className="grid grid-cols-3 border-b border-line">
        {rows.map(([label, value]) => (
          <div key={label} className="border-r border-line px-3 py-2.5 last:border-r-0">
            <p className="font-mono text-[10px] text-ink-3">{label}</p>
            <p className="tabular mt-0.5 font-mono text-[15px] text-ink">{value}</p>
          </div>
        ))}
      </div>

      <div className="px-4 py-3">
        <table className="w-full text-left">
          <thead>
            <tr>
              {['进程', '等待', '周转'].map((head) => (
                <th key={head} className="pb-1 font-mono text-[10px] font-normal text-ink-3">
                  {head}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {metrics.processes.map((row) => (
              <tr key={row.pid}>
                <td className="py-0.5 font-mono text-[11.5px] text-ink">{row.pid}</td>
                <td className="tabular py-0.5 font-mono text-[11.5px] text-ink-2">{row.wait}</td>
                <td className="tabular py-0.5 font-mono text-[11.5px] text-ink-2">
                  {row.turnaround}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="mt-2 font-mono text-[10.5px] text-ink-3">
          CPU 利用率 {(metrics.cpu_utilization * 100).toFixed(0)}% · 总跨度 {metrics.makespan}
        </p>
      </div>
    </div>
  )
}
