import { useState } from 'react'
import { Minus, Plus, Shuffle } from 'lucide-react'
import { cn } from '../../lib/cn'
import { MAX_SIZE, MIN_SIZE, parseItems } from './parseItems'
import { makePreset, PRESETS } from './presets'


const randomItems = (size: number) =>
  Array.from({ length: size }, () => 1 + Math.floor(Math.random() * 99))

interface CustomInputPanelProps {
  items: number[]
  onChange: (items: number[]) => void
  /** 查找类算法需要额外的目标值 */
  targetMode?: boolean
  target?: number
  onTargetChange?: (value: number) => void
  /** 目标值输入框的文案与上限（二叉查找 vs 红黑树删除不同） */
  targetLabel?: string
  targetHint?: string
  targetMax?: number
  /** 应用前自动升序整理（二分查找的前提） */
  sortOnApply?: boolean
}

export function CustomInputPanel({
  items,
  onChange,
  targetMode = false,
  target,
  onTargetChange,
  targetLabel = '目标值',
  targetHint = '在这个有序数组里找它',
  targetMax = 999,
  sortOnApply = false,
}: CustomInputPanelProps) {
  const [draft, setDraft] = useState(items.join(', '))
  const [size, setSize] = useState(items.length)
  const [error, setError] = useState<string | null>(null)

  const apply = (next: number[]) => {
    const values = sortOnApply ? [...next].sort((a, b) => a - b) : next
    setDraft(values.join(', '))
    setSize(values.length)
    setError(null)
    onChange(values)
  }

  const submit = () => {
    const result = parseItems(draft)
    if ('error' in result) {
      setError(result.error)
      return
    }
    if (result.values.join() === items.join()) return
    apply(result.values)
  }

  const changeSize = (delta: number) => {
    const next = Math.min(MAX_SIZE, Math.max(MIN_SIZE, size + delta))
    if (next === size) return
    apply(randomItems(next))
  }

  return (
    <div data-custom-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">自定义输入</span>

        <div className="flex items-center gap-1.5">
          <div className="flex items-center rounded-sm border border-line">
            <button
              type="button"
              onClick={() => changeSize(-1)}
              disabled={size <= MIN_SIZE}
              aria-label="减少数据规模"
              className="inline-flex size-6 items-center justify-center text-ink-3 transition-colors hover:text-ink disabled:opacity-30"
            >
              <Minus size={12} strokeWidth={2} />
            </button>
            <span className="tabular w-5 text-center font-mono text-[12px] text-ink">{size}</span>
            <button
              type="button"
              onClick={() => changeSize(1)}
              disabled={size >= MAX_SIZE}
              aria-label="增加数据规模"
              className="inline-flex size-6 items-center justify-center text-ink-3 transition-colors hover:text-ink disabled:opacity-30"
            >
              <Plus size={12} strokeWidth={2} />
            </button>
          </div>

          <button
            type="button"
            onClick={() => apply(randomItems(size))}
            className="inline-flex h-6 items-center gap-1.5 rounded-sm border border-line px-2 text-[11px] text-ink-2 transition-colors hover:border-line-strong hover:text-ink"
          >
            <Shuffle size={11} strokeWidth={2} />
            随机
          </button>
        </div>
      </div>

      <div className="mt-2.5 flex items-center gap-2">
        <input
          type="text"
          value={draft}
          onChange={(event) => {
            setDraft(event.target.value)
            if (error) setError(null)
          }}
          onKeyDown={(event) => {
            if (event.key === 'Enter') submit()
          }}
          aria-label="自定义数组，逗号或空格分隔"
          aria-invalid={error !== null}
          aria-describedby={error ? 'custom-input-error' : 'custom-input-hint'}
          spellCheck={false}
          className={cn(
            'h-8 min-w-0 flex-1 rounded-sm border bg-surface-sunken px-2.5 font-mono text-[12.5px] text-ink outline-none transition-[color,border-color,box-shadow] placeholder:text-ink-3',
            error
              ? 'border-danger focus:ring-2 focus:ring-danger/15'
              : 'border-line focus:border-accent focus:ring-2 focus:ring-accent/15',
          )}
          placeholder="42, 17, 63, 8"
        />
        <button
          type="button"
          onClick={submit}
          className="h-8 shrink-0 rounded-sm bg-ink px-3 text-[12px] font-medium text-canvas transition-opacity hover:opacity-90 active:scale-[0.98]"
        >
          应用
        </button>
      </div>

      {targetMode && (
        <div className="mt-2.5 flex items-center gap-2">
          <label htmlFor="search-target" className="text-[11px] text-ink-3">
            {targetLabel}
          </label>
          <input
            id="search-target"
            type="number"
            min={1}
            max={targetMax}
            value={target ?? ''}
            onChange={(event) => {
              const next = Number(event.target.value)
              if (!Number.isFinite(next) || event.target.value === '') return
              onTargetChange?.(Math.min(targetMax, Math.max(1, Math.round(next))))
            }}
            aria-label={sortOnApply ? '要查找的目标值' : targetLabel}
            className="h-8 w-24 rounded-sm border border-line bg-surface-sunken px-2.5 font-mono text-[12.5px] text-ink outline-none transition-[color,border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
          />
          <span className="text-[11px] text-ink-3">{targetHint}</span>
        </div>
      )}

      <div className="mt-2 flex items-center justify-between gap-3">
        {targetMode ? (
          <p className="text-[11px] text-ink-3">
            {sortOnApply ? '数组会自动按升序整理' : '数组保持你输入的顺序'}
          </p>
        ) : (
          <div className="flex items-center gap-1">
            {PRESETS.map((preset) => (
              <button
                key={preset.id}
                type="button"
                title={preset.hint}
                onClick={() => apply(makePreset(preset.id, size))}
                className="rounded-full px-2 py-0.5 text-[11px] text-ink-3 transition-colors hover:bg-surface-hover hover:text-ink"
              >
                {preset.label}
              </button>
            ))}
          </div>
        )}

        {error ? (
          <p id="custom-input-error" role="alert" className="text-right text-[11px] text-danger">
            {error}
          </p>
        ) : (
          <p id="custom-input-hint" className="text-right text-[11px] text-ink-3">
            {MIN_SIZE}–{MAX_SIZE} 个正整数
          </p>
        )}
      </div>
    </div>
  )
}
