import { cn } from '../../lib/cn'
import { threadColor, THREAD_STATUS_LABEL, type DeadlockState } from '../../types/deadlock'
import { WaitForGraph } from './WaitForGraph'

const STATUS_TONE: Record<string, string> = {
  running: 'text-ink',
  blocked: 'text-viz-compare',
  done: 'text-viz-sorted',
}

export function DeadlockStage({ state }: { state: DeadlockState }) {
  const threads = state.threads.map((thread) => thread.id)

  return (
    <div className="space-y-3">
      {/* 线程与锁 */}
      <div className="grid gap-3 rounded-lg border border-line bg-surface p-4 shadow-panel sm:grid-cols-2">
        {/* 线程 */}
        <div>
          <p className="font-mono text-[10px] tracking-wide text-ink-3">线程</p>
          <div className="mt-1.5 space-y-2">
            {state.threads.map((thread) => {
              const color = threadColor(thread.id, threads)
              const onCycle = state.cycle.includes(thread.id)
              return (
                <div
                  key={thread.id}
                  data-thread-card
                  data-thread={thread.id}
                  className={cn(
                    'rounded-md border px-3 py-2 transition-colors duration-[var(--dur-base)]',
                    onCycle ? 'border-danger/50 bg-danger-subtle' : 'border-line bg-canvas-subtle/50',
                  )}
                >
                  <div className="flex items-baseline justify-between gap-2">
                    <span className="flex items-center gap-1.5">
                      <span
                        className="size-2 rounded-full"
                        style={{ background: color }}
                        aria-hidden
                      />
                      <span className="font-mono text-[12.5px] font-medium text-ink">
                        {thread.id}
                      </span>
                    </span>
                    <span className={cn('font-mono text-[11px]', STATUS_TONE[thread.status])}>
                      {THREAD_STATUS_LABEL[thread.status]}
                    </span>
                  </div>

                  <div className="mt-1 flex flex-wrap items-center gap-1.5 font-mono text-[10.5px]">
                    <span className="text-ink-3">持有</span>
                    {thread.held.length === 0 ? (
                      <span className="text-ink-3">—</span>
                    ) : (
                      thread.held.map((lock) => (
                        <span
                          key={lock}
                          className="rounded-[3px] bg-canvas-subtle px-1.5 py-0.5 text-ink-2"
                        >
                          {lock}
                        </span>
                      ))
                    )}
                    {thread.blocked_on && (
                      <>
                        <span className="ml-1 text-ink-3">等待</span>
                        <span className="rounded-[3px] bg-viz-compare/12 px-1.5 py-0.5 text-ink">
                          {thread.blocked_on}
                        </span>
                      </>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* 锁 */}
        <div>
          <p className="font-mono text-[10px] tracking-wide text-ink-3">锁</p>
          <div className="mt-1.5 space-y-2">
            {state.locks.map((lock) => (
              <div
                key={lock.name}
                data-lock-card
                data-lock={lock.name}
                className="rounded-md border border-line bg-canvas-subtle/50 px-3 py-2"
              >
                <div className="flex items-baseline justify-between gap-2">
                  <span className="font-mono text-[12.5px] font-medium text-ink">
                    锁 {lock.name}
                  </span>
                  <span className="font-mono text-[11px] text-ink-2">
                    {lock.held_by ? `被 ${lock.held_by} 持有` : '空闲'}
                  </span>
                </div>
                {lock.waiting.length > 0 && (
                  <div className="mt-1 flex flex-wrap items-center gap-1.5 font-mono text-[10.5px]">
                    <span className="text-ink-3">排队</span>
                    {lock.waiting.map((waiter, index) => (
                      <span
                        key={`${waiter}-${index}`}
                        className="rounded-[3px] bg-viz-compare/12 px-1.5 py-0.5 text-ink"
                      >
                        {waiter}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 等待关系图 */}
      <WaitForGraph
        threads={threads}
        waitFor={state.wait_for}
        cycle={state.cycle}
        deadlocked={state.deadlocked}
      />

      {state.deadlocked && (
        <p
          data-deadlock-banner
          className="rounded-md border border-danger/30 bg-danger-subtle px-4 py-2.5 text-[12px] text-danger-ink"
        >
          环已形成：{state.cycle.join(' → ')} → {state.cycle[0]}
          。没有外力介入（比如杀进程或超时释放），这个环永远解不开。
        </p>
      )}
    </div>
  )
}