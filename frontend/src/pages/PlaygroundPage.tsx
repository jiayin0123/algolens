import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Check, Copy, Play } from 'lucide-react'
import { useSearchParams } from 'react-router-dom'
import { FromAlgorithmBanner } from '../features/algorithms/AlgorithmLinks'
import { practiceStarter } from '../features/algorithms/practiceStarter'
import { CodeEditor } from '../features/playground/CodeEditor'
import { PlaygroundStage } from '../features/playground/PlaygroundStage'
import { SatelliteCard } from '../features/playground/SatelliteCard'
import { PRESETS } from '../features/playground/presets'
import { usePlayground } from '../features/playground/usePlayground'
import { PlaybackBar } from '../features/player/PlaybackBar'
import { usePlayer } from '../features/player/usePlayer'
import { cn } from '../lib/cn'
import { type PlaygroundError, type PlaygroundResponse, type PlaygroundStep } from '../types/playground'

export function PlaygroundPage() {
  const [searchParams] = useSearchParams()
  const fromSlug = searchParams.get('from')
  const initialCode = useMemo(() => practiceStarter(fromSlug), [fromSlug])
  const [code, setCode] = useState(initialCode)
  const { data, error: transportError, loading, run } = usePlayground()

  const steps = useMemo(() => data?.steps ?? [], [data])
  const player = usePlayer(steps.length, data)
  const cursor = Math.min(player.cursor, Math.max(steps.length - 1, 0))
  const step = steps[cursor]

  // 用户点了哪张卫星卡（= 手动指定主舞台）。
  // 记住"这份结果"，换了运行结果就自动作废——不用 effect 去重置状态。
  const [pin, setPin] = useState<{ run: PlaygroundResponse | null; name: string } | null>(null)
  const pinned = pin && pin.run === data ? pin.name : null

  const orderedViews = useMemo(() => {
    const views = step?.views ?? []
    if (!pinned) return views
    const index = views.findIndex((view) => view.name === pinned)
    if (index <= 0) return views
    return [views[index], ...views.filter((_, i) => i !== index)]
  }, [step, pinned])

  const mainView = orderedViews[0] ?? null
  const satellites = orderedViews.slice(1, 4)

  const handleRun = useCallback(() => {
    void run(code)
  }, [run, code])

  // 进页面先跑一遍默认代码：不然首屏是一块空白舞台，
  // 用户会以为"这页没做好"而不是"还没点运行"
  const booted = useRef(false)
  useEffect(() => {
    if (booted.current) return
    booted.current = true
    void run(initialCode)
  }, [run, initialCode])

  const [copied, setCopied] = useState(false)
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(code)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1800)
    } catch {
      setCopied(false)
    }
  }

  // 跑完之后把游标挪到"第一帧有东西看"的位置：
  // 第 0 帧通常还停在 def 或 import 上，图和变量都还是空的，
  // 直接停在那一帧会让人以为程序没跑。
  const focused = useRef<PlaygroundResponse | null>(null)
  useEffect(() => {
    if (!data || focused.current === data || data.steps.length < 2) return
    focused.current = data
    const steps = data.steps

    if (steps[0].viz || steps[0].output.length > 0) return

    const firstViz = steps.findIndex((item) => item.viz)
    if (firstViz > 0) {
      player.jump(firstViz)
      return
    }
    const firstOutput = steps.findIndex((item) => item.output.length > 0)
    if (firstOutput > 0) player.jump(firstOutput)
    // 全是无图无输出的帧（比如只有一句 print）：停在最后一帧，让输出可见
    else player.last()
  }, [data, player])

  const applyPreset = (next: string) => {
    setCode(next)
    void run(next)
  }

  // 键盘只接管"播放控制"，输入框里的按键一律放过
  const { toggle, next, prev, first, last } = player
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null
      if (target?.closest('textarea, input, select, button, a, [contenteditable="true"]')) return

      switch (event.key) {
        case ' ':
          event.preventDefault()
          toggle()
          break
        case 'ArrowRight':
          event.preventDefault()
          next()
          break
        case 'ArrowLeft':
          event.preventDefault()
          prev()
          break
        case 'Home':
          event.preventDefault()
          first()
          break
        case 'End':
          event.preventDefault()
          last()
          break
        default:
          break
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [toggle, next, prev, first, last])

  const error = data?.error ?? null
  const lineText =
    step && data ? (data.code_lines[step.code_line - 1] ?? '').trimStart() : ''

  // 屏幕上的帧是不是"这份代码"跑出来的？
  // 改了代码没运行、或者这次运行失败（429/超时）都会让它们对不上——
  // 不提示的话，用户会看到"我改成二叉树了，图还是冒泡"，以为坏了。
  const normalize = (text: string) => text.replace(/\s+$/, '')
  const stale = Boolean(data) && normalize(code) !== normalize((data?.code_lines ?? []).join('\n'))

  return (    <main className="container-page pb-24">
      <nav aria-label="面包屑" className="flex items-center gap-2 pt-6 text-body-sm text-ink-3">
        <span>工具</span>
        <span aria-hidden>/</span>
        <span className="text-ink-2">练习场</span>
      </nav>

      <header className="mt-4 max-w-[54em]">
        <div className="flex flex-wrap items-baseline gap-3">
          <h1 className="text-[30px] leading-[1.15] font-semibold tracking-[-0.02em] text-ink">
            练习场
          </h1>
          <span className="font-mono text-data text-ink-3">Playground</span>
        </div>
        <p className="mt-3 max-w-[44em] text-body text-ink-2">
          从算法库带入一个可运行的练习骨架，改代码、改输入、再运行；也可以完全自由地写 Python。
          代码高亮、数据图、输出三者始终停在同一行——每一步发生什么，由你在图上直接看见。
        </p>
        <p className="mt-2 max-w-[44em] text-[12px] leading-relaxed text-ink-3">
          列表画柱状图，二维表画矩阵，字典的邻接表画图，带 left/right 或 children 的对象画树，
          集合和字符串也有各自的画法。主舞台之外还会并列几张卫星卡（队列、已访问集合、对象属性…），
          <span className="text-ink-2">点一下就能换成主舞台</span>。想固定画某个变量，或者手动标一个位置，用{' '}
          <code className="font-mono">show(x)</code> 和{' '}
          <code className="font-mono">mark(i, kind=&quot;compare&quot;)</code>。
        </p>
        <p className="mt-2 max-w-[44em] text-[12px] leading-relaxed text-ink-3">
          也可以直接把算法库里的源码粘过来：<code className="font-mono">Tracer</code> 和{' '}
          <code className="font-mono">trace</code> 在这里是同名的替身，<code className="font-mono">trace.compare / swap / pivot / focus</code>{' '}
          会翻译成同样的高亮。只有函数定义、没有调用时，会自动拿一列数据跑一次。
        </p>
      </header>

      <FromAlgorithmBanner
        slug={fromSlug}
        note="· 已带入示例输入和 TODO 练习骨架，写完后可以回去对照原版"
      />

      <div
        data-work-area
        className="mt-6 grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_460px] xl:grid-cols-[minmax(0,1fr)_520px]"
      >
        {/* 左：舞台 + 播放 + 变量 + 输出 */}
        <div className="min-w-0 space-y-3">
          {step ? (
            <>
              <RunStateBar
                transportError={transportError}
                stale={stale}
                loading={loading}
                onRun={handleRun}
              />

              <div data-stage-wrapper data-stale={stale || Boolean(transportError) ? 'true' : undefined} className={cn((stale || transportError) && 'opacity-70')}>
                <PlaygroundStage
                  step={step}
                  view={mainView}
                  isPrimary={mainView?.name === step.viz_name}
                />
              </div>

              {satellites.length > 0 && (
                <div data-satellites className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
                  {satellites.map((view) => (
                    <SatelliteCard
                      key={view.name}
                      view={view}
                      onPromote={() => setPin({ run: data, name: view.name })}
                    />
                  ))}
                </div>
              )}

              <div
                data-current-line
                className="flex items-center gap-3 rounded-md border border-line bg-surface px-3.5 py-2"
              >
                <span className="shrink-0 font-mono text-[11px] text-ink-3">
                  第 {step.code_line} 行
                </span>
                <code className="min-w-0 flex-1 truncate font-mono text-[12px] text-ink-2">
                  {lineText || '（空行）'}
                </code>
                {mainView && (
                  <button
                    type="button"
                    onClick={() => setPin(null)}
                    disabled={!pinned}
                    title={pinned ? '回到自动选的主视图' : undefined}
                    className={cn(
                      'shrink-0 rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[10px] text-ink-3',
                      pinned && 'cursor-pointer hover:text-ink',
                    )}
                  >
                    正在看 {mainView.name}
                    {pinned && ' ↺'}
                  </button>
                )}
              </div>

              {data?.auto_call && (
                <p
                  data-auto-call
                  className="rounded-md border border-line bg-canvas-subtle px-3.5 py-2 font-mono text-[11px] text-ink-3"
                >
                  代码里没有调用语句，已自动执行{' '}
                  <span className="text-ink-2">{data.auto_call}</span>
                  <span className="ml-2 text-ink-3">（想换数据就自己写一行调用）</span>
                </p>
              )}

              <PlaybackBar
                cursor={cursor}
                total={player.total}
                playing={player.playing}
                speed={player.speed}
                duration={player.duration}
                onToggle={player.toggle}
                onPrev={player.prev}
                onNext={player.next}
                onReset={player.first}
                onJump={player.jump}
                onSpeed={player.setSpeed}
              />

              {data?.truncated && (
                <p className="rounded-sm bg-warning-subtle px-3 py-2 text-[11px] text-warning-ink">
                  步数用尽，只保留了前 {data.total_steps} 步。改小输入规模或提高步数上限就能看到全部。
                </p>
              )}

              <VariableChips step={step} />

              <OutputConsole lines={step.output} />
            </>
          ) : (
            <EmptyStage loading={loading} transportError={transportError} error={error} onRetry={handleRun} />
          )}
        </div>

        {/* 右：编辑器 */}
        <div className="flex min-w-0 flex-col gap-3 lg:sticky lg:top-[84px]">
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleRun}
              disabled={loading}
              className="inline-flex items-center gap-1.5 rounded-sm bg-ink px-3.5 py-1.5 text-[12.5px] font-medium text-canvas transition-opacity hover:opacity-90 disabled:cursor-progress disabled:opacity-60"
            >
              <Play size={12} fill="currentColor" aria-hidden />
              {loading ? '运行中…' : '运行'}
            </button>

            <button
              type="button"
              onClick={copy}
              className="inline-flex items-center gap-1.5 rounded-sm border border-line bg-surface px-2.5 py-1.5 text-[12px] text-ink-2 transition-colors hover:border-line-strong hover:text-ink"
            >
              {copied ? <Check size={12} className="text-success" aria-hidden /> : <Copy size={12} aria-hidden />}
              {copied ? '已复制' : '复制代码'}
            </button>

            {data && (
              <span className="tabular font-mono text-[11px] text-ink-3">
                {data.total_steps} 步 · {Math.round(data.duration_ms)} ms
              </span>
            )}
          </div>

          <CodeEditor
            value={code}
            onChange={setCode}
            activeLine={step?.code_line ?? 0}
            errorLine={error?.line ?? null}
            disabled={loading}
            onRun={handleRun}
            className="min-h-[320px] max-h-[540px]"
          />

          <div className="flex flex-wrap items-center gap-1.5">
            <span className="font-mono text-[10px] tracking-wide text-ink-3">示例</span>
            {PRESETS.map((preset) => (
              <button
                key={preset.id}
                type="button"
                onClick={() => applyPreset(preset.code)}
                className="rounded-full border border-line px-2.5 py-0.5 font-mono text-[11px] text-ink-3 transition-colors hover:border-line-strong hover:text-ink"
              >
                {preset.label}
              </button>
            ))}
          </div>

          {error && <ErrorBanner error={error} />}
          {transportError && !error && (
            <p className="rounded-md border border-danger/30 bg-danger-subtle px-3.5 py-2.5 text-[12px] text-danger-ink">
              {transportError}
            </p>
          )}
        </div>
      </div>

      <section className="mt-16 max-w-[900px] border-t border-line pt-10">
        <p className="text-label uppercase text-ink-3">约定</p>
        <ul className="mt-4 space-y-2.5 text-[12.5px] leading-relaxed text-ink-2">
          <li>
            能 import 的只有 math、random、collections、heapq、bisect 这类标准库；
            os、sys、socket、subprocess 会被拦下。
          </li>
          <li>单次执行有步数和时间上限，死循环会在几百步后停住并提示，不会拖垮页面。</li>
          <li>
            每一步都是完整快照，所以回退是即时的——和算法页、函数实验室用的是同一个播放器。
          </li>
        </ul>
      </section>
    </main>
  )
}

/**
 * 舞台状态的提示条。
 *
 * 两个容易让人以为"坏了"的场景都在这里交代清楚：
 * 1. 改了代码还没运行 → 图上还是上一次的帧；
 * 2. 这次运行失败（限流 / 超时 / 后端不可用）→ 同样只剩上一次的帧。
 */
function RunStateBar({
  transportError,
  stale,
  loading,
  onRun,
}: {
  transportError: string | null
  stale: boolean
  loading: boolean
  onRun: () => void
}) {
  if (!transportError && !stale) return null

  return (
    <div
      data-run-state
      className={cn(
        'flex flex-wrap items-center gap-3 rounded-md border px-3.5 py-2',
        transportError
          ? 'border-danger/30 bg-danger-subtle'
          : 'border-warning/30 bg-warning-subtle',
      )}
    >
      <p className={cn('min-w-0 flex-1 text-[12px] leading-relaxed', transportError ? 'text-danger-ink' : 'text-ink-2')}>
        {transportError
          ? `本次运行没有成功：${transportError}。下面显示的是上一次的结果。`
          : '代码已修改，下面显示的还是上一次的帧。'}
      </p>
      <button
        type="button"
        onClick={onRun}
        disabled={loading}
        className="shrink-0 rounded-sm bg-ink px-2.5 py-1 text-[11.5px] font-medium text-canvas transition-opacity hover:opacity-90 disabled:opacity-60"
      >
        {loading ? '执行中…' : '重新执行'}
      </button>
    </div>
  )
}

function VariableChips({ step }: { step: PlaygroundStep }) {  const top = step.frames[step.frames.length - 1]
  const entries = Object.entries({ ...step.globals, ...(top?.locals ?? {}) }).slice(0, 10)
  if (entries.length === 0) return null

  return (
    <div data-variable-chips className="flex flex-wrap items-center gap-1.5 rounded-md border border-line bg-surface px-3 py-2">
      <span className="font-mono text-[10px] tracking-wide text-ink-3">变量</span>
      {entries.map(([name, value]) => (
        <span
          key={name}
          className={cn(
            'inline-flex max-w-[240px] items-baseline gap-1 rounded-[3px] px-1.5 py-0.5 font-mono text-[11px]',
            step.changed.includes(name) ? 'value-flash bg-accent-subtle text-ink' : 'text-ink-3',
          )}
        >
          <span className="text-ink-3">{name}</span>
          <span className="truncate text-ink">= {value}</span>
        </span>
      ))}
    </div>
  )
}

function OutputConsole({ lines }: { lines: string[] }) {
  if (lines.length === 0) return null
  return (
    <div data-output className="overflow-hidden rounded-md border border-line bg-surface">
      <div className="flex items-center justify-between border-b border-line px-3.5 py-2">
        <span className="font-mono text-[10px] tracking-wide text-ink-3">输出</span>
        <span className="font-mono text-[10px] text-ink-3">{lines.length} 行</span>
      </div>
      <pre className="max-h-40 overflow-auto px-3.5 py-2.5 font-mono text-[12px] leading-relaxed whitespace-pre-wrap text-ink-2">
        {lines.join('\n')}
      </pre>
    </div>
  )
}

function ErrorBanner({ error }: { error: PlaygroundError }) {
  return (
    <div
      data-playground-error
      className="rounded-md border border-danger/30 bg-danger-subtle px-3.5 py-2.5"
    >
      <p className="font-mono text-[12px] text-danger-ink">
        {error.line ? `第 ${error.line} 行 · ` : ''}
        {error.type}
      </p>
      <p className="mt-1 text-[12px] leading-relaxed text-ink-2">{error.message}</p>
      {error.detail && (
        <code className="mt-1.5 block truncate rounded-[3px] bg-surface/60 px-2 py-1 font-mono text-[11px] text-ink-3">
          {error.detail}
        </code>
      )}
    </div>
  )
}

function EmptyStage({
  loading,
  transportError,
  error,
  onRetry,
}: {
  loading: boolean
  transportError: string | null
  error: PlaygroundError | null
  onRetry: () => void
}) {
  return (
    <div className="flex min-h-[420px] flex-col items-center justify-center gap-3 rounded-lg border border-line bg-surface px-6 text-center">
      {error ? (
        <>
          <p className="font-mono text-[12px] text-danger-ink">
            {error.type}
            {error.line ? ` · 第 ${error.line} 行` : ''}
          </p>
          <p className="max-w-[30em] text-[12px] leading-relaxed text-ink-2">{error.message}</p>
        </>
      ) : transportError ? (
        <>
          <p className="text-body-sm text-ink">{transportError}</p>
          <button
            type="button"
            onClick={onRetry}
            className="mt-1 rounded-sm bg-ink px-3.5 py-1.5 text-[12px] font-medium text-canvas"
          >
            重试
          </button>
        </>
      ) : (
        <p className="text-body-sm text-ink-3">
          {loading ? '正在执行你的代码…' : '点右边「运行」开始'}
        </p>
      )}
    </div>
  )
}
