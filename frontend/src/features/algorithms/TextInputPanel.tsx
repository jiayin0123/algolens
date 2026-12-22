import { useState } from 'react'
import { cn } from '../../lib/cn'

const MAX = 160

export function TextInputPanel({
  text,
  onChange,
  label = '文本输入',
  placeholder = '',
  hint = '',
}: {
  text: string
  onChange: (next: string) => void
  label?: string
  placeholder?: string
  hint?: string
}) {
  const [draft, setDraft] = useState(text)
  const [error, setError] = useState<string | null>(null)

  const apply = (next: string) => {
    const value = next.trim()
    if (!value) {
      setError('输入不能为空')
      return
    }
    if (value.length > MAX) {
      setError(`最多 ${MAX} 个字符`)
      return
    }
    setDraft(value)
    setError(null)
    onChange(value)
  }

  return (
    <div data-custom-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">{label}</span>
        <span className="tabular font-mono text-[11px] text-ink-3">
          {draft.length} / {MAX}
        </span>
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
            if (event.key === 'Enter') apply(draft)
          }}
          aria-label={label}
          aria-invalid={error !== null}
          spellCheck={false}
          className={cn(
            'h-8 min-w-0 flex-1 rounded-sm border bg-surface-sunken px-2.5 font-mono text-[12.5px] text-ink outline-none transition-[color,border-color,box-shadow] placeholder:text-ink-3',
            error
              ? 'border-danger focus:ring-2 focus:ring-danger/15'
              : 'border-line focus:border-accent focus:ring-2 focus:ring-accent/15',
          )}
          placeholder={placeholder}
        />
        <button
          type="button"
          onClick={() => apply(draft)}
          className="h-8 shrink-0 rounded-sm bg-ink px-3 text-[12px] font-medium text-canvas transition-opacity hover:opacity-90 active:scale-[0.98]"
        >
          应用
        </button>
      </div>

      <div className="mt-2 flex items-center justify-between gap-3">
        <p className="text-[11px] text-ink-3">{hint}</p>
        {error && (
          <p id="custom-input-error" role="alert" className="text-right text-[11px] text-danger">
            {error}
          </p>
        )}
      </div>
    </div>
  )
}
