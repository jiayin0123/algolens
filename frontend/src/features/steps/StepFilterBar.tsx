import { cn } from '../../lib/cn'
import type { FilterOption } from './stepFilters'

export function StepFilterBar({
  options,
  active,
  onChange,
}: {
  options: FilterOption[]
  active: string
  onChange: (id: 'all' | 'key' | 'mutation') => void
}) {
  // 只剩"全部"一项就没必要显示这个控件
  if (options.length < 2) return null

  return (
    <div
      data-step-filter
      className="flex flex-wrap items-center gap-1.5 rounded-md border border-line bg-surface px-3 py-2"
    >
      <span className="font-mono text-[10px] tracking-wide text-ink-3">筛选</span>
      {options.map((option) => (
        <button
          key={option.id}
          type="button"
          onClick={() => onChange(option.id)}
          aria-pressed={active === option.id}
          className={cn(
            'rounded-full px-2.5 py-0.5 font-mono text-[11px] transition-colors',
            active === option.id
              ? 'bg-ink text-canvas'
              : 'text-ink-3 hover:bg-surface-hover hover:text-ink',
          )}
        >
          {option.label}
          <span className="ml-1 opacity-60">{option.count}</span>
        </button>
      ))}
    </div>
  )
}