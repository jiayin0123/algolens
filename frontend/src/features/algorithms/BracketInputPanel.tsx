import { useState } from 'react'
import { cn } from '../../lib/cn'

const PRESETS = [
  { label: '嵌套', value: '{[()]}', hint: '三层嵌套，全部配对' },
  { label: '并列', value: '()[]{}', hint: '三对并列，同样合法' },
  { label: '缺右', value: '(()', hint: '扫描完还剩左括号' },
  { label: '错配', value: '({[)]', hint: '右括号和栈顶类型不符' },
]

const MAX = 40
const ALLOWED = /^[()[\]{}]*$/

export function BracketInputPanel({
  text,
  onChange,
}: {
  text: string
  onChange: (next: string) => void
}) {
  const [draft, setDraft] = useState(text)
  const [error, setError] = useState<string | null>(null)

  const apply = (next: string) => {
    if (!next) {
      setError('至少输入一个括号')
      return
    }
    if (next.length > MAX) {
      setError(`最多 ${MAX} 个字符`)
      return
    }
    if (!ALLOWED.test(next)) {
      setError('只能包含 ()[]{} 这六种字符')
      return
    }
    setDraft(next)
    setError(null)
    onChange(next)
  }

  return (
    <div data-custom-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">括号串</span>
        <span className="tabular font-mono text-[11px] text-ink-3">{draft.length} / {MAX}</span>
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
          aria-label="括号串"
          aria-invalid={error !== null}
          spellCheck={false}
          className={cn(
            'h-8 min-w-0 flex-1 rounded-sm border bg-surface-sunken px-2.5 font-mono text-[13px] tracking-[0.15em] text-ink outline-none transition-[color,border-color,box-shadow]',
            error
              ? 'border-danger focus:ring-2 focus:ring-danger/15'
              : 'border-line focus:border-accent focus:ring-2 focus:ring-accent/15',
          )}
          placeholder="{[()]}"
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
        <div className="flex items-center gap-1">
          {PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              title={preset.hint}
              onClick={() => apply(preset.value)}
              className="rounded-full px-2 py-0.5 text-[11px] text-ink-3 transition-colors hover:bg-surface-hover hover:text-ink"
            >
              {preset.label}
            </button>
          ))}
        </div>
        {error ? (
          <p role="alert" className="text-right text-[11px] text-danger">
            {error}
          </p>
        ) : (
          <p className="text-right text-[11px] text-ink-3">只接受 ()[]{}</p>
        )}
      </div>
    </div>
  )
}