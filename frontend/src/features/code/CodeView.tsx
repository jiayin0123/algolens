import { useEffect, useRef, useState } from 'react'
import { cn } from '../../lib/cn'
import { tokenizePython, type TokenKind } from './tokenizePython'
import { tokenizeCpp } from './tokenizeCpp'

const MONO_CHAR = 13 * 0.6 // JetBrains Mono 的字宽比约 0.6em

const TOKEN_CLASS: Record<TokenKind, string> = {
  plain: 'text-ink',
  // 语法色都取 -ink 变体：它们是 13px 文字，贴在 --surface-sunken 上需要 4.5:1
  keyword: 'text-accent',
  builtin: 'text-ink',
  string: 'text-success-ink',
  number: 'text-warning-ink',
  comment: 'text-ink-3 italic',
  // 执行记录器：让它退到背景里，但保留可读性（它确实参与了运行）
  trace: 'text-ink-3',
}

interface CodeViewProps {
  lines: string[]
  /** 1 起；超出范围时不高亮，避免越界渲染 */
  activeLine: number
  filename?: string
  /** 不传就按 flex 撑满父容器；传了则固定高度 */
  maxHeight?: number
  /** 外部控制尺寸：`lg:flex-1` 让面板吃掉父容器的剩余高度 */
  className?: string
  /** 哪些行是可跳转的（有对应步骤）。不传则全部不可点。 */
  jumpableLines?: Set<number>
  /** 点击某一行。配合 jumpableLines 实现"点代码跳回那一步执行" */
  onLineClick?: (line: number) => void
  /** 当前展示的语言；默认 Python，保持函数实验室原有调用不变 */
  language?: 'python' | 'cpp'
  /** 传入后显示 Python / C++ 切换按钮 */
  onLanguageChange?: (language: 'python' | 'cpp') => void
  /** 代码上方的一行说明，例如 C++ 是静态参考实现 */
  notice?: string
}

/**
 * 只读代码面板。
 * 刻意不引 Monaco：这里只需要"行号 + 高亮 + 单行选中"，
 * 而 Monaco 单独一个 chunk 就接近 1MB。接口保持简单，未来要换实现不改页面。
 */
export function CodeView({
  lines,
  activeLine,
  filename = 'algorithm.py',
  maxHeight,
  className,
  jumpableLines,
  onLineClick,
  language = 'python',
  onLanguageChange,
  notice,
}: CodeViewProps) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const activeRef = useRef<HTMLDivElement>(null)
  const [following, setFollowing] = useState(true)
  const resumeTimer = useRef<number | null>(null)

  const inRange = activeLine >= 1 && activeLine <= lines.length

  // 自动跟随：当前行落在"舒适区"（上下各留 20%）之外才滚动。
  // 只看是否可见是不够的——正好贴边的那一行虽然可见，读起来很难受。
  useEffect(() => {
    const scroller = scrollRef.current
    const row = activeRef.current
    if (!scroller || !row || !following) return

    const top = scroller.scrollTop
    const height = scroller.clientHeight
    const rowTop = row.offsetTop
    const rowBottom = rowTop + row.offsetHeight

    if (rowTop >= top + height * 0.2 && rowBottom <= top + height * 0.8) return

    const target = rowTop - height / 2 + row.offsetHeight / 2
    // 用瞬时定位而不是平滑滚动：连续单步时平滑滚动会被下一次调用打断，
    // 结果停在半路，当前行反而贴边
    scroller.scrollTo({ top: Math.max(0, target), behavior: 'auto' })
  }, [activeLine, following])

  useEffect(
    () => () => {
      if (resumeTimer.current) window.clearTimeout(resumeTimer.current)
    },
    [],
  )

  const suspendFollowing = () => {
    setFollowing(false)
    if (resumeTimer.current) window.clearTimeout(resumeTimer.current)
    resumeTimer.current = window.setTimeout(() => setFollowing(true), 3000)
  }

  return (
    <div
      data-code-view
      data-code-active-line={inRange ? activeLine : -1}
      className={cn(
        'flex flex-col overflow-hidden rounded-md border border-line bg-surface-sunken',
        className,
      )}
    >
      <div className="flex shrink-0 items-center justify-between gap-3 border-b border-line px-3.5 py-2">
        <span className="min-w-0 truncate font-mono text-[11px] text-ink-3">{filename}</span>
        {onLanguageChange ? (
          <div
            role="group"
            aria-label="代码语言"
            className="flex shrink-0 items-center gap-1"
          >
            <span className="mr-1 font-mono text-[11px] text-ink-3">只读</span>
            {(['python', 'cpp'] as const).map((item) => (
              <button
                key={item}
                type="button"
                aria-pressed={language === item}
                onClick={() => onLanguageChange(item)}
                className={cn(
                  'rounded-[3px] px-1.5 py-0.5 font-mono text-[10.5px] transition-colors',
                  language === item
                    ? 'bg-ink text-canvas'
                    : 'text-ink-3 hover:bg-surface-hover hover:text-ink',
                )}
              >
                {item === 'python' ? 'Python' : 'C++'}
              </button>
            ))}
          </div>
        ) : (
          <span className="shrink-0 font-mono text-[11px] text-ink-3">Python · 只读</span>
        )}
      </div>
      {notice && (
        <p className="border-b border-line px-3.5 py-2 text-[11px] leading-relaxed text-ink-3">
          {notice}
        </p>
      )}

      <div
        ref={scrollRef}
        onWheel={suspendFollowing}
        onTouchMove={suspendFollowing}
        className="relative min-h-0 flex-1 overflow-auto py-2"
        style={maxHeight ? { maxHeight } : undefined}
      >
        {lines.map((line, index) => {
          const lineNo = index + 1
          const isActive = inRange && lineNo === activeLine
          const lead = line.length - line.trimStart().length
          const jumpable = Boolean(onLineClick && jumpableLines?.has(lineNo))
          return (
            <div
              key={lineNo}
              ref={isActive ? activeRef : undefined}
              data-code-line={lineNo}
              data-jumpable={jumpable ? 'true' : undefined}
              onClick={jumpable ? () => onLineClick?.(lineNo) : undefined}
              title={jumpable ? '跳到这一行首次执行的那一步' : undefined}
              className={cn(
                'group relative flex gap-3 px-3 transition-colors duration-[var(--dur-fast)]',
                isActive && 'bg-accent/10',
                jumpable && 'cursor-pointer hover:bg-surface-hover',
              )}
            >
              {isActive && (
                <span
                  className="absolute inset-y-0 left-0 w-0.5 bg-accent"
                  aria-hidden
                />
              )}
              <span
                className={cn(
                  'tabular w-5 shrink-0 select-none text-right font-mono text-[12px] leading-6',
                  isActive ? 'text-accent' : 'text-ink-3',
                  // 可跳转的行：行号在 hover 时变成强调色，给一个可点的暗示
                  jumpable && 'group-hover:text-accent',
                )}
              >
                {lineNo}
              </span>
              <code
                className="min-w-0 flex-1 font-mono text-[13px] whitespace-pre-wrap"
                // 悬挂缩进：长行折行后，续行对齐到语句自身的起始列，
                // 而不是回到第 0 列（在 Python 里那看起来像语法错误）
                style={
                  lead > 0
                    ? {
                        paddingLeft: lead * MONO_CHAR,
                        textIndent: -lead * MONO_CHAR,
                        lineHeight: '24px',
                      }
                    : { lineHeight: '24px' }
                }
              >
                {(language === 'cpp' ? tokenizeCpp(line) : tokenizePython(line)).map((token, i) => (
                  <span key={i} className={TOKEN_CLASS[token.kind]}>
                    {token.text}
                  </span>
                ))}
              </code>
            </div>
          )
        })}
      </div>
    </div>
  )
}
