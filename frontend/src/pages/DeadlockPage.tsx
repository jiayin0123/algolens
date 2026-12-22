import { useEffect, useMemo } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { FromAlgorithmBanner, RelatedAlgorithms } from '../features/algorithms/AlgorithmLinks'
import { DeadlockStage } from '../features/deadlock/DeadlockStage'
import { useDeadlockDemos, useDeadlockRun } from '../features/deadlock/useDeadlock'
import { PlaybackBar } from '../features/player/PlaybackBar'
import { usePlayer } from '../features/player/usePlayer'
import { cn } from '../lib/cn'
import { DEADLOCK_EVENT_LABEL, type DeadlockEvent } from '../types/deadlock'

const EVENT_TONE: Record<DeadlockEvent, string> = {
  acquire: 'bg-success-subtle text-success-ink',
  block: 'bg-warning-subtle text-warning-ink',
  release: 'bg-canvas-subtle text-ink-2',
  wake: 'bg-accent-subtle text-accent',
  deadlock: 'bg-danger-subtle text-danger-ink',
  done: 'bg-canvas-subtle text-ink-2',
}

export function DeadlockPage() {
  const { slug = 'classic' } = useParams()
  const [searchParams] = useSearchParams()
  const demos = useDeadlockDemos()
  const { data: run, error, loading, retry } = useDeadlockRun(slug)

  const steps = useMemo(() => run?.steps ?? [], [run])
  const player = usePlayer(steps.length, run)
  const cursor = Math.min(player.cursor, Math.max(steps.length - 1, 0))
  const step = steps[cursor]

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
        <span>进程同步</span>
        <span aria-hidden>/</span>
        <span className="text-ink-2">死锁</span>
      </nav>

      <header className="mt-6 max-w-[54em]">
        <h1 className="text-display-2 text-ink">死锁</h1>
        <p className="mt-5 max-w-[38em] text-body-lg text-ink-2">
          两个线程各持一把锁、各等对方那把——等待关系一旦成环，谁也无法推进。
          下面是两个对照演示：交叉加锁会死锁，统一加锁顺序不会。
        </p>
      </header>

      <FromAlgorithmBanner slug={searchParams.get('from')} />

      {/* 演示切换 */}
      <div className="mt-7 flex flex-wrap items-center gap-1.5">
        {(demos ?? []).map((demo) => (
          <Link
            key={demo.slug}
            to={`/deadlock/${demo.slug}`}
            className={cn(
              'inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-[12px] transition-colors',
              demo.slug === slug
                ? 'bg-ink text-canvas'
                : 'text-ink-2 hover:bg-surface-hover hover:text-ink',
            )}
          >
            {demo.title}
            <span
              className={cn(
                'rounded-full px-1 py-0.5 font-mono text-[9.5px]',
                demo.outcome === 'deadlock'
                  ? demo.slug === slug
                    ? 'bg-canvas/20 text-canvas'
                    : 'bg-danger-subtle text-danger-ink'
                  : demo.slug === slug
                    ? 'bg-canvas/20 text-canvas'
                    : 'bg-success-subtle text-success-ink',
              )}
            >
              {demo.outcome === 'deadlock' ? '死锁' : '安全'}
            </span>
          </Link>
        ))}
      </div>

      <div className="mt-8 grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="space-y-3">
          {run && step ? (
            <>
              <DeadlockStage state={step.state} />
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
              <p className="px-1 font-mono text-[11px] text-ink-3">
                空格 播放 · ← → 单步 · Home/End 首尾
              </p>
            </>
          ) : (
            <div className="flex min-h-[420px] flex-col items-center justify-center gap-3 rounded-lg border border-line bg-surface px-6 text-center">
              {error ? (
                <>
                  <p className="text-body-sm text-ink">{error}</p>
                  <button
                    type="button"
                    onClick={retry}
                    className="mt-1 rounded-sm bg-ink px-3.5 py-1.5 text-[12px] font-medium text-canvas"
                  >
                    重试
                  </button>
                </>
              ) : (
                <p className="text-body-sm text-ink-3">
                  {loading ? '正在模拟…' : '暂无数据'}
                </p>
              )}
            </div>
          )}
        </div>

        {/* 右侧：当前步骤 + 调度脚本 */}
        <div className="space-y-3">
          {run && step && (
            <>
              <div className="overflow-hidden rounded-md border border-line bg-surface">
                <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-2.5">
                  <div className="flex items-center gap-2">
                    <span className="text-body-sm font-medium text-ink">第 {step.step} 步</span>
                    <span
                      className={cn(
                        'rounded-full px-2 py-0.5 font-mono text-[11px]',
                        EVENT_TONE[step.event],
                      )}
                    >
                      {DEADLOCK_EVENT_LABEL[step.event]}
                    </span>
                  </div>
                  <span className="tabular font-mono text-data text-ink-3">
                    共 {run.total_steps} 步
                  </span>
                </div>
                <p className="px-4 py-4 text-body text-ink">{step.description}</p>
              </div>

              {/* 脚本：明确告诉用户这是安排好的顺序 */}
              <div className="rounded-md border border-line bg-surface">
                <div className="border-b border-line px-4 py-2.5">
                  <span className="text-body-sm font-medium text-ink">执行顺序</span>
                </div>
                <ol className="px-4 py-3">
                  {run.script.map((line, index) => (
                    <li
                      key={`${line}-${index}`}
                      className="flex items-baseline gap-2 py-0.5 font-mono text-[11.5px] text-ink-2"
                    >
                      <span className="text-ink-3">{index + 1}</span>
                      {line}
                    </li>
                  ))}
                </ol>
                <p className="border-t border-line px-4 py-2.5 text-[11px] leading-relaxed text-ink-3">
                  这个顺序是**刻意安排**的，用来展示最坏的交叉。
                  真实运行中线程调度由操作系统决定，不保证这个顺序，
                  所以死锁并不是每次都会发生——这正是它难排查的原因。
                </p>
              </div>
            </>
          )}
        </div>
      </div>

      {/* 讲解 */}
      <section className="mt-16 grid max-w-[1200px] gap-10 border-t border-line pt-12 lg:grid-cols-[200px_1fr]">
        <div>
          <p className="text-label uppercase text-ink-3">原理</p>
          <h2 className="mt-3 text-h2 text-ink">四个条件同时成立</h2>
        </div>
        <div className="space-y-6">
          <Point title="互斥">
            一把锁同一时刻只能被一个线程持有。这是锁的定义，也是死锁的第一个前提。
          </Point>
          <Point title="持有并等待">
            线程拿着 A 不放，同时又去申请 B。两个线程都这么做，各持一把就卡住了。
          </Point>
          <Point title="不可剥夺">
            锁不能被强行抢走。如果系统允许抢占，环就能被打破——但普通互斥锁不允许。
          </Point>
          <Point title="循环等待">
            等待关系连成环：T1 等 T2、T2 等 T1。这是唯一一个**可以靠编程习惯打破**的条件。
          </Point>
          <p className="max-w-[38em] text-body text-ink-2">
            所以工程上最常见的做法是第四个条件：所有线程按**同一顺序**申请锁。
            第二个演示（统一加锁顺序）做的就是这件事——它让"循环"在结构上不可能出现。
          </p>
        </div>
      </section>

      <section className="mt-16 max-w-[1200px] border-t border-line pt-12">
        <div className="flex flex-wrap items-center gap-3">
          <Link
            to="/scheduling"
            className="inline-flex items-center gap-2 rounded-sm border border-line bg-surface px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
          >
            <ArrowLeft size={14} /> 返回调度算法
          </Link>
        </div>
      </section>

      <RelatedAlgorithms to="/deadlock" />
    </main>
  )
}

function Point({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="border-l-2 border-line pl-4">
      <h3 className="text-h3 text-ink">{title}</h3>
      <p className="mt-2 max-w-[38em] text-body text-ink-2">{children}</p>
    </div>
  )
}
