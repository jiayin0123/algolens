import { cn } from '../../lib/cn'
import { formatCell, type Cell, type MatrixState, type Step } from '../../types/step'

const TONE: Record<string, string> = {
  active: 'border-viz-visited/60 bg-viz-visited/15 text-ink',
  compare: 'border-viz-compare/60 bg-viz-compare/15 text-ink',
  swap: 'border-viz-swap/60 bg-viz-swap/15 text-ink',
  pivot: 'border-viz-pivot/60 bg-viz-pivot/15 text-ink',
  sorted: 'border-viz-sorted/60 bg-viz-sorted/15 text-ink',
}

/**
 * 矩阵 / 表格。
 *
 * 两种东西会落到这里：DP 的二维表，和 dict 这种"键值表"。
 * 单元格高亮用 target = "matrix[行][列]"，和数组同一套语义。
 */
export function MatrixStage({
  step,
  title,
  hint,
}: {
  step: Step
  title?: string
  hint?: string
}) {
  const state = step.state as MatrixState
  const rows = state.rows
  const columns = Math.max(...rows.map((row) => row.length), 1)

  const hot = new Map<string, string>()
  for (const highlight of step.highlights) {
    const matched = /^matrix\[(\d+)\]\[(\d+)\]$/.exec(highlight.target)
    if (matched) hot.set(`${matched[1]}:${matched[2]}`, highlight.kind)
  }

  const cellOf = (row: Cell[], col: number): Cell => row[col] ?? ''

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">{title ?? '矩阵'}</span>
          <span className="tabular font-mono text-data text-ink-3">
            {rows.length} × {columns}
          </span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {hint ?? (state.col_labels ? '表格' : '二维表')}
        </span>
      </div>

      <div className="overflow-auto px-4 py-4">
        <table className="mx-auto border-separate border-spacing-1">
          {state.col_labels && (
            <thead>
              <tr>
                {state.row_labels && <th className="w-8" />}
                {state.col_labels.map((label, index) => (
                  <th
                    key={index}
                    className="px-1 font-mono text-[10px] font-normal tracking-wide text-ink-3"
                  >
                    {label ?? ''}
                  </th>
                ))}
              </tr>
            </thead>
          )}
          <tbody>
            {rows.map((row, rowIndex) => (
              <tr key={rowIndex}>
                {state.row_labels && (
                  <th className="pr-1 text-right font-mono text-[11px] font-normal text-ink-3">
                    {state.row_labels[rowIndex] ?? ''}
                  </th>
                )}
                {Array.from({ length: columns }, (_, colIndex) => {
                  const kind = hot.get(`${rowIndex}:${colIndex}`)
                  return (
                    <td
                      key={colIndex}
                      data-matrix-cell={`${rowIndex}-${colIndex}`}
                      className={cn(
                        'min-w-[42px] rounded-[3px] border px-2 py-1 text-center font-mono text-[12px] transition-colors duration-[var(--dur-base)]',
                        kind
                          ? TONE[kind] ?? TONE.active
                          : 'border-line bg-canvas-subtle text-ink-2',
                      )}
                    >
                      {formatCell(cellOf(row, colIndex))}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
        {state.truncated && (
          <p className="mt-2 text-center font-mono text-[10px] text-ink-3">
            只显示前 {rows.length} 行 / {columns} 列
          </p>
        )}
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
        <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
          <span className="size-2 rounded-full bg-viz-visited" aria-hidden />
          刚刚变化
        </span>
      </div>
    </div>
  )
}
