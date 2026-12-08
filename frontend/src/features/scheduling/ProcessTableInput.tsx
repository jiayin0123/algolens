import { Minus, Plus } from 'lucide-react'
import { cn } from '../../lib/cn'
import type { ProcessSpec } from '../../types/scheduling'

const MAX_ROWS = 8
const LIMITS = { arrival: [0, 20], burst: [1, 10], priority: [1, 9] } as const

const PRESETS = [
  {
    label: '经典对比',
    hint: '四种算法在这组输入上结果全都不一样',
    processes: [
      { pid: 'P1', arrival: 0, burst: 7, priority: 3 },
      { pid: 'P2', arrival: 0, burst: 4, priority: 1 },
      { pid: 'P3', arrival: 0, burst: 1, priority: 2 },
    ],
  },
  {
    label: '错峰到达',
    hint: '到达时间不同，更接近真实场景',
    processes: [
      { pid: 'P1', arrival: 0, burst: 5, priority: 3 },
      { pid: 'P2', arrival: 1, burst: 3, priority: 1 },
      { pid: 'P3', arrival: 2, burst: 1, priority: 2 },
      { pid: 'P4', arrival: 4, burst: 2, priority: 2 },
    ],
  },
  {
    label: '长作业堵车',
    hint: '一个长作业 + 三个短作业，看 FCFS 怎么被拖垮',
    processes: [
      { pid: 'P1', arrival: 0, burst: 9, priority: 1 },
      { pid: 'P2', arrival: 1, burst: 1, priority: 2 },
      { pid: 'P3', arrival: 2, burst: 1, priority: 2 },
      { pid: 'P4', arrival: 3, burst: 1, priority: 2 },
    ],
  },
]

function clamp(value: number, [min, max]: readonly [number, number]) {
  return Math.min(max, Math.max(min, Math.round(value)))
}

interface Props {
  processes: ProcessSpec[]
  quantum: number
  onChange: (next: { processes: ProcessSpec[]; quantum: number }) => void
}

export function ProcessTableInput({ processes, quantum, onChange }: Props) {
  const update = (index: number, patch: Partial<ProcessSpec>) => {
    const next = processes.map((process, i) => (i === index ? { ...process, ...patch } : process))
    onChange({ processes: next, quantum })
  }

  const addRow = () => {
    if (processes.length >= MAX_ROWS) return
    const used = new Set(processes.map((p) => p.pid))
    let n = 1
    while (used.has(`P${n}`)) n += 1
    onChange({
      processes: [
        ...processes,
        { pid: `P${n}`, arrival: 0, burst: 3, priority: 2 },
      ],
      quantum,
    })
  }

  const removeRow = (index: number) => {
    if (processes.length <= 1) return
    onChange({ processes: processes.filter((_, i) => i !== index), quantum })
  }

  return (
    <div data-process-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">进程与参数</span>
        <div className="flex items-center gap-2">
          <label className="flex items-center gap-1.5">
            <span className="text-[11px] text-ink-3">时间片</span>
            <input
              type="number"
              min={1}
              max={6}
              value={quantum}
              aria-label="时间片大小"
              onChange={(event) => {
                const value = Number(event.target.value)
                if (Number.isFinite(value)) {
                  onChange({ processes, quantum: clamp(value, [1, 6]) })
                }
              }}
              className="h-7 w-14 rounded-sm border border-line bg-surface-sunken px-1.5 text-center font-mono text-[12px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
            />
          </label>
          <button
            type="button"
            onClick={addRow}
            disabled={processes.length >= MAX_ROWS}
            className="inline-flex h-7 items-center gap-1 rounded-sm border border-line px-2 text-[11px] text-ink-2 transition-colors hover:border-line-strong hover:text-ink disabled:opacity-40"
          >
            <Plus size={11} /> 进程
          </button>
        </div>
      </div>

      {/* 表头 */}
      <div className="mt-2.5 grid grid-cols-[1fr_1fr_1fr_1fr_24px] items-center gap-1.5 border-b border-line pb-1">
        {['PID', '到达', '执行', '优先级', ''].map((head, index) => (
          <span
            key={`${head}-${index}`}
            className="font-mono text-[10px] tracking-wide text-ink-3"
          >
            {head}
          </span>
        ))}
      </div>

      <div className="mt-1 space-y-1">
        {processes.map((process, index) => (
          <div
            key={index}
            className="grid grid-cols-[1fr_1fr_1fr_1fr_24px] items-center gap-1.5"
          >
            <input
              type="text"
              value={process.pid}
              aria-label={`第 ${index + 1} 行 PID`}
              maxLength={8}
              onChange={(event) => update(index, { pid: event.target.value })}
              className="h-7 min-w-0 rounded-sm border border-line bg-surface-sunken px-1.5 font-mono text-[11.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
            />
            <input
              type="number"
              min={LIMITS.arrival[0]}
              max={LIMITS.arrival[1]}
              value={process.arrival}
              aria-label={`第 ${index + 1} 行到达时间`}
              onChange={(event) => {
                const value = Number(event.target.value)
                if (Number.isFinite(value)) {
                  update(index, { arrival: clamp(value, LIMITS.arrival) })
                }
              }}
              className="tabular h-7 min-w-0 rounded-sm border border-line bg-surface-sunken px-1.5 font-mono text-[11.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
            />
            <input
              type="number"
              min={LIMITS.burst[0]}
              max={LIMITS.burst[1]}
              value={process.burst}
              aria-label={`第 ${index + 1} 行执行时间`}
              onChange={(event) => {
                const value = Number(event.target.value)
                if (Number.isFinite(value)) {
                  update(index, { burst: clamp(value, LIMITS.burst) })
                }
              }}
              className="tabular h-7 min-w-0 rounded-sm border border-line bg-surface-sunken px-1.5 font-mono text-[11.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
            />
            <input
              type="number"
              min={LIMITS.priority[0]}
              max={LIMITS.priority[1]}
              value={process.priority}
              aria-label={`第 ${index + 1} 行优先级`}
              onChange={(event) => {
                const value = Number(event.target.value)
                if (Number.isFinite(value)) {
                  update(index, { priority: clamp(value, LIMITS.priority) })
                }
              }}
              className="tabular h-7 min-w-0 rounded-sm border border-line bg-surface-sunken px-1.5 font-mono text-[11.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
            />
            <button
              type="button"
              onClick={() => removeRow(index)}
              disabled={processes.length <= 1}
              aria-label={`删除第 ${index + 1} 行`}
              className="inline-flex size-6 items-center justify-center rounded-sm text-ink-3 transition-colors hover:bg-surface-hover hover:text-ink disabled:opacity-30"
            >
              <Minus size={11} />
            </button>
          </div>
        ))}
      </div>

      <div className="mt-2 flex items-center justify-between gap-3">
        <div className="flex items-center gap-1">
          {PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              title={preset.hint}
              onClick={() => onChange({ processes: [...preset.processes], quantum })}
              className="rounded-full px-2 py-0.5 text-[11px] text-ink-3 transition-colors hover:bg-surface-hover hover:text-ink"
            >
              {preset.label}
            </button>
          ))}
        </div>
        <p className={cn('text-right text-[11px]', 'text-ink-3')}>
          1–{MAX_ROWS} 个 · 优先级数字越小越急
        </p>
      </div>
    </div>
  )
}