import { cn } from '../../lib/cn'

const PRESETS = [
  { label: '经典', n: 5, k: 2, hint: 'J(5,2)=3，最常用来讲解的例子' },
  { label: '小规模', n: 6, k: 3, hint: '淘汰节奏更快，队列转得少' },
  { label: '大一点', n: 10, k: 4, hint: '步数更多，能看清 rotate 的规律' },
]

export function JosephusInputPanel({
  n,
  k,
  onChange,
}: {
  n: number
  k: number
  onChange: (next: { n: number; k: number }) => void
}) {
  const clampN = (value: number) => Math.min(20, Math.max(3, Math.round(value)))
  const clampK = (value: number) => Math.min(9, Math.max(2, Math.round(value)))

  return (
    <div data-custom-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">参数</span>
        <span className="font-mono text-[11px] text-ink-3">
          J({n}, {k})
        </span>
      </div>

      <div className="mt-2.5 grid grid-cols-2 gap-2">
        <label className="flex items-center gap-2">
          <span className="w-8 shrink-0 text-[11px] text-ink-3">人数</span>
          <input
            type="number"
            min={3}
            max={20}
            value={n}
            aria-label="总人数"
            onChange={(event) => {
              const value = Number(event.target.value)
              if (Number.isFinite(value)) onChange({ n: clampN(value), k })
            }}
            className="h-8 w-full min-w-0 rounded-sm border border-line bg-surface-sunken px-2 font-mono text-[12.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
          />
        </label>

        <label className="flex items-center gap-2">
          <span className="w-8 shrink-0 text-[11px] text-ink-3">间隔</span>
          <input
            type="number"
            min={2}
            max={9}
            value={k}
            aria-label="报数间隔"
            onChange={(event) => {
              const value = Number(event.target.value)
              if (Number.isFinite(value)) onChange({ n, k: clampK(value) })
            }}
            className="h-8 w-full min-w-0 rounded-sm border border-line bg-surface-sunken px-2 font-mono text-[12.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
          />
        </label>
      </div>

      <div className="mt-2 flex items-center justify-between gap-3">
        <div className="flex items-center gap-1">
          {PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              title={preset.hint}
              onClick={() => onChange({ n: preset.n, k: preset.k })}
              className={cn(
                'rounded-full px-2 py-0.5 text-[11px] transition-colors',
                n === preset.n && k === preset.k
                  ? 'bg-surface-hover text-ink'
                  : 'text-ink-3 hover:bg-surface-hover hover:text-ink',
              )}
            >
              {preset.label}
            </button>
          ))}
        </div>
        <p className="text-right text-[11px] text-ink-3">3–20 人 · 间隔 2–9</p>
      </div>
    </div>
  )
}