import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, Check, Link2 } from 'lucide-react'
import { AnalysisPage } from './AnalysisPage'
import { DifficultyBadge } from '../components/ui/DifficultyBadge'
import { CodeView } from '../features/code/CodeView'
import { CustomInputPanel } from '../features/algorithms/CustomInputPanel'
import { BracketInputPanel } from '../features/algorithms/BracketInputPanel'
import { JosephusInputPanel } from '../features/algorithms/JosephusInputPanel'
import { GraphInputPanel } from '../features/algorithms/GraphInputPanel'
import { TextInputPanel } from '../features/algorithms/TextInputPanel'
import { ComplexityChart } from '../features/algorithms/ComplexityChart'
import { cppCodeFor } from '../features/algorithms/cpp'
import { decodeItems, decodeTarget, encodeItems, decodeStep, useCopyLink } from '../features/algorithms/shareLink'
import { makePreset } from '../features/algorithms/presets'
import { useRun } from '../features/algorithms/useRun'
import { getContent, type AlgorithmContent } from '../features/algorithms/content'
import { extensionsFor } from '../features/algorithms/extensions'
import { DEFAULT_INPUT } from '../features/algorithms/data/bubbleSort'

const DEFAULT_TARGET = 42
const DEFAULT_BRACKETS = '{[()]}'
const DEFAULT_JOSEPHUS = { n: 6, k: 3 }
const DEFAULT_GRAPH = {
  edges: 'A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2',
  start: 'A',
}
import { CATALOG, findAlgorithm } from '../features/algorithms/catalog'
import { PlaybackBar } from '../features/player/PlaybackBar'
import { usePlayer } from '../features/player/usePlayer'
import { StepPanel } from '../features/steps/StepPanel'
import { StepFilterBar } from '../features/steps/StepFilterBar'
import { applyFilter, availableFilters, type FilterId } from '../features/steps/stepFilters'
import { Visualizer } from '../features/visualization/Visualizer'
import { KIND_ORDER } from '../features/visualization/vizKinds'

export function AlgorithmPage() {
  const { slug = '' } = useParams()
  const entry = findAlgorithm(slug)
  const content = getContent(slug)

  // 算法分析类页面不走 Step 协议，交给专门的页面组件
  if (entry?.category === 'analysis') return <AnalysisPage slug={slug} />

  if (!entry) {
    return (
      <main className="container-page py-24">
        <p className="text-label uppercase text-ink-3">404</p>
        <h1 className="mt-3 text-h1 text-ink">没有这个算法</h1>
        <Link
          to="/algorithms"
          className="mt-6 inline-flex items-center gap-2 text-body-sm text-accent hover:underline"
        >
          <ArrowLeft size={14} /> 返回算法库
        </Link>
      </main>
    )
  }

  if (!entry.available || !content) {
    return (
      <main className="container-page py-24">
        <p className="text-label uppercase text-ink-3">即将上线</p>
        <h1 className="mt-3 text-h2 text-ink">{entry.name}</h1>
        <p className="mt-4 max-w-[32em] text-body text-ink-2">
          这个算法的可视化还在实现中。每加一个算法都要补齐三件套：后端执行与步骤记录、教学文案、对应的可视化能力，
          缺一件就不算完成。
        </p>
        <Link
          to="/algorithms"
          className="mt-8 inline-flex items-center gap-2 rounded-sm bg-ink px-4 py-2 text-body-sm font-medium text-canvas"
        >
          <ArrowLeft size={14} /> 看看已上线的算法
        </Link>
      </main>
    )
  }

  return <AlgorithmView content={content} />
}

function AlgorithmView({ content }: { content: AlgorithmContent }) {
  const kind = content.inputKind ?? 'array'
  const extensions = extensionsFor(content.slug)
  const cppLines = cppCodeFor(content.slug)
  const [codeLanguage, setCodeLanguage] = useState<'python' | 'cpp'>(() => {
    try {
      return window.localStorage.getItem('algolens.codeLanguage') === 'cpp' ? 'cpp' : 'python'
    } catch {
      return 'python'
    }
  })
  const changeCodeLanguage = (next: 'python' | 'cpp') => {
    setCodeLanguage(next)
    try {
      window.localStorage.setItem('algolens.codeLanguage', next)
    } catch {
      // 隐私模式下 localStorage 可能不可用，切换本身仍然生效
    }
  }
  const showingCpp = codeLanguage === 'cpp' && cppLines !== null
  const isSearch = kind === 'search'
  const targetMode = isSearch || kind === 'tree-target'
  const [searchParams, setSearchParams] = useSearchParams()

  // 深链接：URL 里带了合法输入就用它，否则回落到默认值。
  // 只在首次渲染时读一次，之后由用户操作驱动。
  const [items, setItemsState] = useState<number[]>(
    () => decodeItems(searchParams.get('items')) ?? content.defaultItems ?? DEFAULT_INPUT,
  )
  const [target, setTargetState] = useState<number>(
    () => decodeTarget(searchParams.get('target')) ?? DEFAULT_TARGET,
  )
  const [text, setTextState] = useState<string>(
    () => searchParams.get('text') ?? content.defaultText ?? DEFAULT_BRACKETS,
  )
  const [josephus, setJosephusState] = useState<{ n: number; k: number }>(() => ({
    n: Number(searchParams.get('n')) || DEFAULT_JOSEPHUS.n,
    k: Number(searchParams.get('k')) || DEFAULT_JOSEPHUS.k,
  }))
  const [graph, setGraphState] = useState<{ edges: string; start: string }>(() => ({
    edges: searchParams.get('edges') ?? content.defaultEdges ?? DEFAULT_GRAPH.edges,
    start: searchParams.get('start') ?? content.defaultStart ?? DEFAULT_GRAPH.start,
  }))

  // 输入变化时把参数写回 URL（replace，不堆积历史记录）
  const syncUrl = (patch: Record<string, string | null>) => {
    setSearchParams(
      (prev) => {
        const params = new URLSearchParams(prev)
        for (const [key, value] of Object.entries(patch)) {
          if (value === null) params.delete(key)
          else params.set(key, value)
        }
        return params
      },
      { replace: true },
    )
  }

  const setItems = (next: number[]) => {
    setItemsState(next)
    syncUrl({ items: encodeItems(next) })
  }

  const setTarget = (next: number) => {
    setTargetState(next)
    if (targetMode) syncUrl({ target: String(next) })
  }

  const setText = (next: string) => {
    setTextState(next)
    syncUrl({ text: next })
  }

  const setJosephus = (next: { n: number; k: number }) => {
    setJosephusState(next)
    syncUrl({ n: String(next.n), k: String(next.k) })
  }

  const setGraph = (next: { edges: string; start: string }) => {
    setGraphState(next)
    syncUrl({ edges: next.edges, start: next.start })
  }

  const { state: copyState, copy } = useCopyLink()

  // 查找类算法的前提是升序，这里统一整理一次
  const ordered = useMemo(
    () => (isSearch ? [...items].sort((a, b) => a - b) : items),
    [isSearch, items],
  )

  // 参数形状由 inputKind 决定，对应后端不同的 Pydantic 模型
  const params = useMemo(() => {
    if (kind === 'brackets') return { text }
    if (kind === 'text') return { text }
    if (kind === 'josephus') return { n: josephus.n, k: josephus.k }
    if (kind === 'graph') return { edges: graph.edges, start: graph.start }
    if (targetMode) return { items: ordered, target }
    return { items: ordered }
  }, [kind, targetMode, ordered, target, text, josephus, graph])

  const { data: run, error, loading, retry } = useRun(content.slug, params)
  const allSteps = useMemo(() => run?.steps ?? [], [run])

  // 步骤筛选：默认看全部。切换后游标在"筛选后的序列"里走，
  // 但每一帧本身仍是完整快照，代码行与状态依然一一对应。
  const [filter, setFilter] = useState<FilterId>('all')
  const filterOptions = useMemo(() => availableFilters(allSteps), [allSteps])
  const steps = useMemo(() => applyFilter(allSteps, filter), [allSteps, filter])

  const player = usePlayer(steps.length, steps)
  const cursor = Math.min(player.cursor, Math.max(steps.length - 1, 0))
  const step = steps[cursor]

  // 深链接里的 step：把帧序号带进 URL，方便"发给别人看第 23 步"
  const initialStep = useRef(Number(decodeStep(searchParams.get('step'))))
  const stepApplied = useRef(false)
  useEffect(() => {
    if (!run || stepApplied.current) return
    stepApplied.current = true
    const wanted = initialStep.current
    if (wanted > 0 && steps.length > 0) {
      player.jump(Math.min(wanted, steps.length - 1))
    }
    // 只在第一次拿到数据时执行
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [run, steps.length])

  // 游标变化写回 URL（replace，不堆历史）；第 1 帧不写，保持链接干净
  useEffect(() => {
    if (!run) return
    setSearchParams(
      (prev) => {
        const next = new URLSearchParams(prev)
        if (cursor === 0) next.delete('step')
        else next.set('step', String(cursor))
        return next
      },
      { replace: true },
    )
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cursor, run])

  // 代码行 → 该行首次执行的那一步。这是 code_line 精确性的直接回报：
  // 点第 6 行就能跳到"执行第 6 行"的那一刻。
  const firstStepOfLine = useMemo(() => {
    const map = new Map<number, number>()
    steps.forEach((item, index) => {
      if (!map.has(item.code_line)) map.set(item.code_line, index)
    })
    return map
  }, [steps])
  const jumpableLines = useMemo(() => new Set(firstStepOfLine.keys()), [firstStepOfLine])

  // 图例只显示这个算法真正用到的语义
  const kinds = useMemo(() => {
    const used = new Set<string>()
    for (const item of steps) {
      for (const highlight of item.highlights) used.add(highlight.kind)
    }
    return KIND_ORDER.filter((kind) => used.has(kind))
  }, [steps])

  const { toggle, next, prev, first, last } = player

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null
      if (target?.closest('input, textarea, select, button, a, [contenteditable="true"]')) return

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
        case 'r':
        case 'R':
          event.preventDefault()
          first()
          break
        default:
          break
      }
    }

    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [toggle, next, prev, first, last])

  return (
    // 和页头共用同一个容器，保证左边缘对齐；舞台因此拿到接近 1000px 的宽度
    <main className="container-page pb-24">
      {/* 面包屑 */}
      <nav aria-label="面包屑" className="flex items-center gap-2 pt-6 text-body-sm text-ink-3">
        <Link to="/algorithms" className="transition-colors hover:text-ink">
          算法库
        </Link>
        <span aria-hidden>/</span>
        <span>{content.categoryName}</span>
        <span aria-hidden>/</span>
        <span className="text-ink-2">{content.title}</span>
      </nav>

      {/* 标题区 */}
      <header className="mt-4 max-w-[54em]">
        <div className="flex flex-wrap items-baseline gap-3">
          <h1 className="text-[30px] leading-[1.15] font-semibold tracking-[-0.02em] text-ink">{content.title}</h1>
          <span className="font-mono text-data text-ink-3">{content.en}</span>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="rounded-full bg-canvas-subtle px-2 py-0.5 text-label text-ink-2">
            {content.categoryName}
          </span>
          <DifficultyBadge level={content.difficulty} />
          {content.complexity.stable !== null && (
            <span className="rounded-full bg-canvas-subtle px-2 py-0.5 text-label text-ink-2">
              {content.complexity.stable ? '稳定' : '不稳定'}
            </span>
          )}
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={copy}
            aria-live="polite"
            className="inline-flex items-center gap-1.5 rounded-sm border border-line bg-surface px-2.5 py-1.5 text-[12px] text-ink-2 transition-colors hover:border-line-strong hover:text-ink"
          >
            {copyState === 'copied' ? (
              <>
                <Check size={12} className="text-success" aria-hidden />
                链接已复制
              </>
            ) : copyState === 'failed' ? (
              <>复制失败，请手动复制地址栏</>
            ) : (
              <>
                <Link2 size={12} aria-hidden />
                复制此配置的链接
              </>
            )}
          </button>
          <span className="text-[11.5px] text-ink-3">
            链接里带着当前输入，发给别人能直接复现
          </span>
          <Link
            to={`/playground?from=${content.slug}`}
            className="inline-flex items-center gap-1.5 rounded-sm border border-line bg-surface px-2.5 py-1.5 text-[12px] text-ink-2 transition-colors hover:border-line-strong hover:text-ink"
          >
            去练习场写这题
          </Link>
        </div>
      </header>

      {/* 主舞台 + 代码/步骤。两栏各自粘住，右栏锁定视口高度，
          保证「舞台 / 代码 / 解说」三者在同一屏内。 */}
      <div data-work-area className="mt-5 grid items-stretch gap-6 lg:min-h-[660px] lg:grid-cols-[minmax(0,1fr)_420px] xl:grid-cols-[minmax(0,1fr)_480px]">
        <div className="min-w-0 space-y-3 lg:sticky lg:top-[84px] lg:self-start">
          {run && step ? (
            <>
              <Visualizer
                step={step}
                kinds={kinds}
                treeTitle={content.visualTitle}
                treeHint={content.visualHint}
                matrixTitle={content.visualTitle}
                matrixHint={content.visualHint}
              />
              <StepFilterBar
                options={filterOptions}
                active={filter}
                onChange={(next) => {
                  setFilter(next)
                  player.first()
                }}
              />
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
              {run.truncated && (
                <p className="rounded-sm bg-warning-subtle px-3 py-2 text-[11px] text-warning">
                  步骤过多，只保留了前 {run.total_steps} 步。
                </p>
              )}
            </>
          ) : (
            <StagePlaceholder error={error} loading={loading} onRetry={retry} />
          )}

          <p className="px-1 font-mono text-[11px] text-ink-3">
            空格 播放 · ← → 单步 · Home/End 首尾 · R 重置
          </p>
        </div>

        {/* 右栏：解说在上、代码在下。
            不锁视口高度——左栏已经没有输入面板，两栏自然等高，
            一屏就能同时看到舞台、解说和代码。 */}
        <div className="flex min-h-0 min-w-0 flex-col gap-3 lg:[contain:size]">
          {run && step ? (
            <>
              {/* 解说放在代码**上面**：它是这一页最该被读的文字。
                  放在下面的话，会被代码面板挤到屏幕外，看图时读不到。 */}
              <StepPanel step={step} total={run.total_steps} />
              <CodeView
                className="min-h-[220px] lg:min-h-0 lg:flex-1"
                lines={showingCpp ? cppLines : run.code.lines}
                activeLine={showingCpp ? 0 : step.code_line}
                filename={showingCpp ? run.filename.replace(/\.py$/, '.cpp') : run.filename}
                jumpableLines={showingCpp ? undefined : jumpableLines}
                onLineClick={
                  showingCpp
                    ? undefined
                    : (line) => {
                        const index = firstStepOfLine.get(line)
                        if (index !== undefined) player.jump(index)
                      }
                }
                language={showingCpp ? 'cpp' : 'python'}
                onLanguageChange={changeCodeLanguage}
                notice={
                  showingCpp
                    ? 'C++ 参考实现，不参与当前逐帧执行；切回 Python 看行号高亮。'
                    : undefined
                }
              />
            </>
          ) : (
            <div className="h-[420px] rounded-md border border-line bg-surface-sunken" aria-hidden />
          )}
        </div>
      </div>

      {/* "试一试"引导：给一个反直觉的观察点，按钮直接套用预设输入 */}
        {content.insight && !isSearch && kind === 'array' && (
          <div
            data-insight
            className="rounded-md border border-accent/25 bg-accent-subtle/60 px-4 py-3"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="text-[12.5px] font-medium text-ink">{content.insight.title}</p>
                <p className="mt-1 text-[11.5px] leading-relaxed text-ink-2">
                  {content.insight.body}
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setItems(makePreset(content.insight!.preset, ordered.length))
                  player.first()
                }}
                className="mt-0.5 shrink-0 rounded-sm bg-ink px-2.5 py-1.5 text-[11.5px] font-medium text-canvas transition-opacity hover:opacity-90"
              >
                {content.insight.cta}
              </button>
            </div>
          </div>
        )}

      {/* 简介放在工作区**下方**：先把工具给出来，再读说明。
          放上面会把舞台和解说一起挤出首屏。 */}
      <p className="mt-6 max-w-[52em] text-body text-ink-2">{content.summary}</p>

      {/* 输入面板单独放在工作区下方：
          它是"改参数"的地方，不需要和舞台、代码挤在同一屏。
          留在左栏会把整行撑高，把右栏的解说挤出屏幕。 */}
      <div className="mt-6 grid max-w-[720px]">
        {kind === 'brackets' ? (
          <BracketInputPanel text={text} onChange={setText} />
        ) : kind === 'text' ? (
          <TextInputPanel
            text={text}
            onChange={setText}
            label={content.textLabel}
            placeholder={content.textPlaceholder}
            hint={content.textHint}
          />
        ) : kind === 'josephus' ? (
          <JosephusInputPanel n={josephus.n} k={josephus.k} onChange={setJosephus} />
        ) : kind === 'graph' ? (
          <GraphInputPanel edges={graph.edges} start={graph.start} onChange={setGraph} />
        ) : (
          <CustomInputPanel
            items={ordered}
            onChange={setItems}
            targetMode={targetMode}
            target={target}
            onTargetChange={setTarget}
            targetLabel={kind === 'tree-target' ? '要删除的值' : undefined}
            targetHint={kind === 'tree-target' ? '删除后红黑性质仍成立' : undefined}
            targetMax={kind === 'tree-target' ? 99 : undefined}
            sortOnApply={isSearch}
          />
        )}
      </div>

      {/* 原理 */}
      <section className="mt-20 grid max-w-[1200px] gap-10 border-t border-line pt-12 lg:grid-cols-[200px_1fr]">
        <div>
          <p className="text-label uppercase text-ink-3">原理</p>
          <h2 className="mt-3 text-h2 text-ink">它是怎么工作的</h2>
        </div>

        <div className="space-y-8">
          {content.principle.map((item, index) => (
            <div key={item.title} className="grid grid-cols-[32px_1fr] gap-4">
              <span className="font-mono text-data text-ink-3">
                {String(index + 1).padStart(2, '0')}
              </span>
              <div>
                <h3 className="text-h3 text-ink">{item.title}</h3>
                <p className="mt-2 max-w-[38em] text-body text-ink-2">{item.body}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 复杂度 */}
      <section className="mt-16 grid max-w-[1200px] gap-10 border-t border-line pt-12 lg:grid-cols-[200px_1fr]">
        <div>
          <p className="text-label uppercase text-ink-3">复杂度</p>
          <h2 className="mt-3 text-h2 text-ink">时间与空间代价</h2>
        </div>

        <div>
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_340px]">
            <dl className="border-t border-line">
              {[
                ['最好情况', content.complexity.best, content.complexity.notes.best],
                ['平均情况', content.complexity.avg, content.complexity.notes.avg],
                ['最坏情况', content.complexity.worst, content.complexity.notes.worst],
                ['空间复杂度', content.complexity.space, content.complexity.notes.space],
              ].map(([label, value, note]) => (
                <div
                  key={label}
                  className="grid grid-cols-[80px_84px_1fr] items-baseline gap-3 border-b border-line py-3.5"
                >
                  <dt className="text-body-sm text-ink-2">{label}</dt>
                  <dd className="font-mono text-data whitespace-nowrap text-ink">{value}</dd>
                  <p className="text-body-sm text-ink-3">{note}</p>
                </div>
              ))}
            </dl>

            <ComplexityChart highlight={content.complexity.curve} />
          </div>

          <div className="mt-10">
            <p className="text-label uppercase text-ink-3">常见误区</p>
            <ul className="mt-4 space-y-3">
              {content.pitfalls.map((pitfall) => (
                <li key={pitfall} className="flex gap-3 text-body-sm text-ink-2">
                  <span className="mt-2 size-1 shrink-0 rounded-full bg-ink-3" aria-hidden />
                  {pitfall}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* 下一步：主线是去练习场；函数实验室和进程管理是可选的延伸 */}
      <section data-next-steps className="mt-16 max-w-[1200px] border-t border-line pt-12">
        <p className="text-label uppercase text-ink-3">下一步</p>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          <Link
            to={`/playground?from=${content.slug}`}
            className="group rounded-md border border-ink bg-ink p-5 text-canvas transition-transform duration-200 hover:-translate-y-0.5"
          >
            <span className="font-mono text-[10px] tracking-wide text-canvas/70">练习场</span>
            <h3 className="mt-2 flex items-center gap-2 text-h3 text-canvas">
              去练习场写这题
              <ArrowRight
                size={15}
                className="transition-transform group-hover:translate-x-0.5"
                aria-hidden
              />
            </h3>
            <p className="mt-2 max-w-[34em] text-body-sm text-canvas/80">
              已带入「{content.title}」的示例输入和 TODO 练习骨架，改完直接运行。
            </p>
          </Link>

          {extensions.map((extension) => (
            <Link
              key={extension.to}
              to={`${extension.to}?from=${content.slug}`}
              className="group rounded-md border border-line bg-surface p-5 transition-[transform,border-color] duration-200 hover:-translate-y-0.5 hover:border-line-strong"
            >
              <span className="font-mono text-[10px] tracking-wide text-ink-3">
                {extension.kind === 'function' ? '函数实验室' : '进程管理'}
              </span>
              <h3 className="mt-2 flex items-center gap-2 text-h3 text-ink">
                {extension.label}
                <ArrowRight
                  size={15}
                  className="text-ink-3 transition-transform group-hover:translate-x-0.5"
                  aria-hidden
                />
              </h3>
              <p className="mt-2 max-w-[34em] text-body-sm text-ink-2">{extension.hint}</p>
            </Link>
          ))}
        </div>

        <div className="mt-6 flex flex-wrap items-center gap-3">
          <Link
            to="/algorithms"
            className="inline-flex items-center gap-2 rounded-sm border border-line bg-surface px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
          >
            <ArrowLeft size={14} /> 返回算法库
          </Link>
          <span className="text-body-sm text-ink-3">
            主线是「算法库 ⇄ 练习场」；函数实验室和进程管理是往下深挖的支线
          </span>
          <span className="text-body-sm text-ink-3">
            已上线 {CATALOG.filter((item) => item.available).length} / {CATALOG.length} 个
          </span>
        </div>
      </section>
    </main>
  )
}

function StagePlaceholder({
  error,
  loading,
  onRetry,
}: {
  error: string | null
  loading: boolean
  onRetry: () => void
}) {
  return (
    <div className="flex min-h-[420px] flex-col items-center justify-center gap-3 rounded-lg border border-line bg-surface px-6 text-center">
      {error ? (
        <>
          <p className="text-body-sm text-ink">{error}</p>
          <p className="max-w-[30em] text-[12px] leading-relaxed text-ink-3">
            每一步都由 Python 后端真实执行后返回。确认后端已在 8000 端口启动。
          </p>
          <button
            type="button"
            onClick={onRetry}
            className="mt-1 rounded-sm bg-ink px-3.5 py-1.5 text-[12px] font-medium text-canvas transition-opacity hover:opacity-90"
          >
            重试
          </button>
        </>
      ) : (
        <p className="text-body-sm text-ink-3">
          {loading ? '正在向后端请求执行步骤…' : '暂无数据'}
        </p>
      )}
    </div>
  )
}
