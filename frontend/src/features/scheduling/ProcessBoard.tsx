import { cn } from '../../lib/cn'
import {
  colorOf,
  PROCESS_STATE_LABEL,
  type ProcessSnapshot,
  type ScheduleState,
} from '../../types/scheduling'

const STATE_TONE: Record<ProcessSnapshot['state'], string> = {
  new: 'text-ink-3',
  ready: 'text-ink-2',
  running: 'text-accent',
  terminated: 'text-viz-sorted',
}

/** CPU + 就绪队列 + 进程表。三块合成一个面板，避免堆卡片。 */
export function ProcessBoard({ state }: { state: ScheduleState }) {
  const pids = state.processes.map((p) => p.pid)

  return (
    <div className="overflow-hidden rounded-md border border-line bg-surface">
      {/* CPU 与就绪队列 */}
      <div className="flex flex-wrap items-stretch gap-0 border-b border-line">
        <div className="flex min-w-[150px] flex-1 flex-col justify-center border-r border-line px-4 py-3">
          <span className="font-mono text-[10px] tracking-wide text-ink-3">CPU</span>
          {state.cpu ? (
            <span className="mt-1 flex items-center gap-1.5">
              <span
                className="size-2 rounded-full"
                style={{ background: colorOf(state.cpu, pids) }}
                aria-hidden
              />
              <span data-cpu className="font-mono text-[15px] font-medium text-ink">
                {state.cpu}
              </span>
            </span>
          ) : (
            <span data-cpu className="mt-1 font-mono text-[15px] text-ink-3">
              空闲
            </span>
          )}
        </div>

        <div className="flex min-w-[200px] flex-[2] flex-col justify-center px-4 py-3">
          <span className="font-mono text-[10px] tracking-wide text-ink-3">
            就绪队列 {state.ready.length > 0 && `（${state.ready.length}）`}
          </span>
          <div className="mt-1 flex flex-wrap items-center gap-1.5">
            {state.ready.length === 0 ? (
              <span className="font-mono text-[11.5px] text-ink-3">空</span>
            ) : (
              state.ready.map((pid, index) => (
                <span
                  key={`${pid}-${index}`}
                  data-ready-item
                  className="rounded-[3px] border-l-2 px-1.5 py-0.5 font-mono text-[11.5px] text-ink"
                  style={{
                    borderLeftColor: colorOf(pid, pids),
                    backgroundColor: `color-mix(in srgb, ${colorOf(pid, pids)} 12%, transparent)`,
                  }}
                >
                  {pid}
                </span>
              ))
            )}
          </div>
        </div>

        <div className="flex min-w-[110px] flex-col justify-center border-l border-line px-4 py-3">
          <span className="font-mono text-[10px] tracking-wide text-ink-3">当前时刻</span>
          <span className="tabular mt-1 font-mono text-[15px] font-medium text-ink">
            t = {state.time}
          </span>
        </div>
      </div>

      {/* 进程表 */}
      <div className="overflow-x-auto">
        <table className="w-full min-w-[520px] border-collapse text-left">
          <thead>
            <tr className="border-b border-line">
              {['进程', '到达', '执行', '状态', '已运行', '剩余', '等待'].map((head) => (
                <th
                  key={head}
                  className="px-3 py-2 font-mono text-[10px] font-normal tracking-wide text-ink-3"
                >
                  {head}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {state.processes.map((process) => {
              const done = process.burst - process.remaining
              return (
                <tr
                  key={process.pid}
                  data-process-row
                  data-pid={process.pid}
                  className="border-b border-line/60 last:border-0"
                >
                  <td className="px-3 py-1.5">
                    <span className="flex items-center gap-1.5">
                      <span
                        className="size-1.5 rounded-full"
                        style={{ background: colorOf(process.pid, pids) }}
                        aria-hidden
                      />
                      <span className="font-mono text-[12px] text-ink">{process.pid}</span>
                    </span>
                  </td>
                  <td className="tabular px-3 py-1.5 font-mono text-[11.5px] text-ink-2">
                    {process.arrival}
                  </td>
                  <td className="tabular px-3 py-1.5 font-mono text-[11.5px] text-ink-2">
                    {process.burst}
                  </td>
                  <td className={cn('px-3 py-1.5 font-mono text-[11.5px]', STATE_TONE[process.state])}>
                    {PROCESS_STATE_LABEL[process.state]}
                  </td>
                  <td className="tabular px-3 py-1.5 font-mono text-[11.5px] text-ink-3">{done}</td>
                  <td className="tabular px-3 py-1.5 font-mono text-[11.5px] text-ink">
                    {process.remaining}
                  </td>
                  <td className="tabular px-3 py-1.5 font-mono text-[11.5px] text-ink-3">
                    {process.wait}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}