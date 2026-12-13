import { useEffect, useRef } from 'react'
import { cn } from '../../lib/cn'
import { tokenizePython, type TokenKind } from '../code/tokenizePython'

const TOKEN_CLASS: Record<TokenKind, string> = {
  plain: 'text-ink',
  keyword: 'text-accent',
  builtin: 'text-ink',
  string: 'text-success-ink',
  number: 'text-warning-ink',
  comment: 'text-ink-3 italic',
  trace: 'text-ink-3',
}

const LINE_HEIGHT = 24
const GUTTER = 52 // 行号列宽 + 间距，输入层用同样的左内边距对齐
const INDENT = '    '

interface CodeEditorProps {
  value: string
  onChange: (next: string) => void
  /** 1 起；0 表示没有高亮行 */
  activeLine: number
  /** 出错行：用错误色标出来 */
  errorLine?: number | null
  disabled?: boolean
  onRun?: () => void
  filename?: string
  className?: string
  /** 传了就固定高度，不传由父容器决定 */
  maxHeight?: number
}

/**
 * 可编辑的代码面板。
 *
 * 实现方式是"两层叠在一起"：底下是带语法色和当前行高亮的只读层，
 * 上面盖一个文字透明的 textarea。不引 CodeMirror / Monaco 的理由和 CodeView 一样：
 * 这个项目只需要"编辑 + 高亮 + 当前行"，而 Monaco 一个 chunk 就接近 1MB。
 *
 * 两层必须严格对齐，所以字号、行高、内边距、换行规则全部写死成常量。
 */
export function CodeEditor({
  value,
  onChange,
  activeLine,
  errorLine = null,
  disabled = false,
  onRun,
  filename = 'main.py',
  className,
  maxHeight,
}: CodeEditorProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const lines = value.split('\n')

  // 外部换了一份代码（点了示例）时，把光标挪到开头，避免停在越界位置
  useEffect(() => {
    const textarea = textareaRef.current
    if (!textarea) return
    if (textarea.selectionStart > value.length) {
      textarea.setSelectionRange(value.length, value.length)
    }
  }, [value])

  const replaceSelection = (text: string) => {
    const textarea = textareaRef.current
    if (!textarea) return
    const { selectionStart, selectionEnd } = textarea
    const next = value.slice(0, selectionStart) + text + value.slice(selectionEnd)
    onChange(next)
    // 等 React 把新值写回 DOM 之后再摆光标，否则会被重置到末尾
    requestAnimationFrame(() => {
      textarea.setSelectionRange(selectionStart + text.length, selectionStart + text.length)
    })
  }

  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') {
      event.preventDefault()
      onRun?.()
      return
    }

    if (event.key === 'Tab') {
      event.preventDefault()
      if (event.shiftKey) {
        // 反缩进：把当前行行首的 4 个空格（或不足 4 个）删掉
        const textarea = event.currentTarget
        const start = value.lastIndexOf('\n', textarea.selectionStart - 1) + 1
        const head = value.slice(start, start + 4)
        if (head.trim() === '') {
          const cut = head.length === 4 ? 4 : head.length
          const next = value.slice(0, start) + value.slice(start + cut)
          onChange(next)
          requestAnimationFrame(() => {
            const caret = Math.max(start, textarea.selectionStart - cut)
            textarea.setSelectionRange(caret, caret)
          })
        }
        return
      }
      replaceSelection(INDENT)
      return
    }

    if (event.key === 'Enter') {
      event.preventDefault()
      const textarea = event.currentTarget
      const caret = textarea.selectionStart
      const lineStart = value.lastIndexOf('\n', caret - 1) + 1
      const current = value.slice(lineStart, caret)
      const indent = current.match(/^[ \t]*/)?.[0] ?? ''
      // 冒号结尾多缩一层，这是写 Python 时最常按的一次回车
      const extra = current.trimEnd().endsWith(':') ? INDENT : ''
      replaceSelection('\n' + indent + extra)
    }
  }

  return (
    <div
      data-code-editor
      data-code-active-line={activeLine > 0 ? activeLine : -1}
      className={cn(
        'flex min-h-0 flex-col overflow-hidden rounded-md border border-line bg-surface-sunken',
        className,
      )}
    >
      <div className="flex shrink-0 items-center justify-between border-b border-line px-3.5 py-2">
        <span className="font-mono text-[11px] text-ink-3">{filename}</span>
        <span className="font-mono text-[11px] text-ink-3">Python · Ctrl/⌘+Enter 运行</span>
      </div>

      <div className="relative min-h-0 flex-1 overflow-auto py-2" style={maxHeight ? { maxHeight } : undefined}>
        <div className="relative min-h-full">
          {/* 只读的渲染层：语法色、当前行、出错行 */}
          <div aria-hidden className="pointer-events-none select-none">
            {lines.map((line, index) => {
              const lineNo = index + 1
              const isActive = lineNo === activeLine
              const isError = lineNo === errorLine
              return (
                <div
                  key={lineNo}
                  data-code-line={lineNo}
                  className={cn(
                    'relative flex items-start gap-3',
                    isActive && 'bg-accent/10',
                    isError && 'bg-danger-subtle',
                  )}
                  style={{ lineHeight: `${LINE_HEIGHT}px` }}
                >
                  {(isActive || isError) && (
                    <span
                      className={cn('absolute inset-y-0 left-0 w-0.5', isError ? 'bg-danger' : 'bg-accent')}
                      aria-hidden
                    />
                  )}
                  <span
                    className={cn(
                      'tabular w-[40px] shrink-0 select-none pr-3 text-right font-mono text-[12px]',
                      isError ? 'text-danger' : isActive ? 'text-accent' : 'text-ink-3',
                    )}
                  >
                    {lineNo}
                  </span>
                  <code className="min-w-0 flex-1 pr-3 font-mono text-[13px] whitespace-pre-wrap break-words">
                    {line.length === 0 ? '\u200b' : tokenizePython(line).map((token, i) => (
                      <span key={i} className={TOKEN_CLASS[token.kind]}>
                        {token.text}
                      </span>
                    ))}
                  </code>
                </div>
              )
            })}
          </div>

          {/* 输入层：文字透明，只留下光标和选区 */}
          <textarea
            ref={textareaRef}
            value={value}
            onChange={(event) => onChange(event.target.value)}
            onKeyDown={handleKeyDown}
            readOnly={disabled}
            spellCheck={false}
            autoCapitalize="off"
            autoCorrect="off"
            aria-label="Python 代码编辑区"
            className={cn(
              'absolute inset-0 size-full resize-none overflow-hidden bg-transparent font-mono text-[13px] whitespace-pre-wrap break-words text-transparent caret-ink outline-none selection:bg-accent/25',
              disabled && 'cursor-progress',
            )}
            style={{
              lineHeight: `${LINE_HEIGHT}px`,
              paddingLeft: GUTTER,
              paddingRight: 12,
              paddingTop: 0,
              paddingBottom: 0,
              tabSize: 4,
            }}
          />
        </div>
      </div>
    </div>
  )
}
