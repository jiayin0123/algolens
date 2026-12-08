import { useState } from 'react'
import { cn } from '../../lib/cn'

const PRESETS = [
  {
    label: '经典 5 点',
    edges: 'A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2',
    start: 'A',
    hint: '直连不是最短，绕行反而更近',
  },
  {
    label: '树形',
    edges: 'A-B, A-C, B-D, B-E, C-F',
    start: 'A',
    hint: '没有环，三种算法顺序差异最明显',
  },
  {
    label: '带环',
    edges: 'A-B, A-C, B-D, C-D, D-E',
    start: 'A',
    hint: '有环，能看出"已访问就不再处理"',
  },
]

const MAX = 400
const EDGE_PATTERN = /^[A-Za-z0-9一-龥]+(-[A-Za-z0-9一-龥]+(:\d+(\.\d+)?)?)(,[A-Za-z0-9一-龥]+(-[A-Za-z0-9一-龥]+(:\d+(\.\d+)?)?)?)*$/

interface Props {
  edges: string
  start: string
  onChange: (next: { edges: string; start: string }) => void
}

export function GraphInputPanel({ edges, start, onChange }: Props) {
  const [draft, setDraft] = useState(edges)
  const [startDraft, setStartDraft] = useState(start)
  const [error, setError] = useState<string | null>(null)

  const apply = (nextEdges: string, nextStart: string) => {
    const normalized = nextEdges.replace(/\s+/g, '').replace(/[;；]/g, ',')
    if (!normalized) {
      setError('边表不能为空')
      return
    }
    if (normalized.length > MAX) {
      setError(`最多 ${MAX} 个字符`)
      return
    }
    if (!EDGE_PATTERN.test(normalized)) {
      setError('格式应为 A-B 或 A-B:4，多条用逗号分隔')
      return
    }
    if (!nextStart.trim()) {
      setError('起点不能为空')
      return
    }
    setDraft(normalized)
    setStartDraft(nextStart.trim())
    setError(null)
    onChange({ edges: normalized, start: nextStart.trim() })
  }

  return (
    <div data-custom-input className="rounded-md border border-line bg-surface p-3.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-body-sm font-medium text-ink">边表</span>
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
            if (event.key === 'Enter') apply(draft, startDraft)
          }}
          aria-label="边表"
          aria-invalid={error !== null}
          spellCheck={false}
          className={cn(
            'h-8 min-w-0 flex-1 rounded-sm border bg-surface-sunken px-2.5 font-mono text-[12.5px] text-ink outline-none transition-[color,border-color,box-shadow]',
            error
              ? 'border-danger focus:ring-2 focus:ring-danger/15'
              : 'border-line focus:border-accent focus:ring-2 focus:ring-accent/15',
          )}
          placeholder="A-B:4, A-C:2"
        />
        <label className="flex shrink-0 items-center gap-1.5">
          <span className="text-[11px] text-ink-3">起点</span>
          <input
            type="text"
            value={startDraft}
            onChange={(event) => setStartDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter') apply(draft, startDraft)
            }}
            maxLength={8}
            aria-label="起点节点"
            className="h-8 w-14 rounded-sm border border-line bg-surface-sunken px-2 text-center font-mono text-[12.5px] text-ink outline-none transition-[border-color,box-shadow] focus:border-accent focus:ring-2 focus:ring-accent/15"
          />
        </label>
        <button
          type="button"
          onClick={() => apply(draft, startDraft)}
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
              onClick={() => {
                setDraft(preset.edges)
                setStartDraft(preset.start)
                apply(preset.edges, preset.start)
              }}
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
          <p className="text-right text-[11px] text-ink-3">A-B 或 A-B:4</p>
        )}
      </div>
    </div>
  )
}