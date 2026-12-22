import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { Check, ArrowLeft, Link2 } from 'lucide-react'
import { CodeView } from '../features/code/CodeView'
import { FromAlgorithmBanner, RelatedAlgorithms } from '../features/algorithms/AlgorithmLinks'
import { CallStackStage } from '../features/functions/CallStackStage'
import {
  applyFunctionFilter,
  functionFilterOptions,
  type FunctionFilterId,
} from '../features/functions/filters'
import { useFunctionDetail, useFunctionRun } from '../features/functions/useFunctionRun'
import { PlaybackBar } from '../features/player/PlaybackBar'
import { usePlayer } from '../features/player/usePlayer'
import { StepFilterBar } from '../features/steps/StepFilterBar'
import { decodeStep, useCopyLink } from '../features/algorithms/shareLink'
import { cn } from '../lib/cn'
import { EVENT_LABEL, type FunctionStep } from '../types/function'

const DIFFICULTY_LABEL: Record<string, string> = {
  beginner: '入门',
  intermediate: '进阶',
  advanced: '高阶',
}

export function FunctionDetailPage() {
  const { slug = '' } = useParams()
  const [searchParams, setSearchParams] = useSearchParams()

  const { data: run, error, loading, retry } = useFunctionRun(slug)
  const detail = useFunctionDetail(slug)
  const { state: copyState, copy } = useCopyLink()

  const allSteps = useMemo(() => run?.steps ?? [], [run])

  // 步骤筛选：函数页的噪声是逐行执行，筛掉它才看得清栈的变化
  const [filter, setFilter] = useState<FunctionFilterId>('all')
  const filterOptions = useMemo(() => functionFilterOptions(allSteps), [allSteps])
  const steps = useMemo(() => applyFunctionFilter(allSteps, filter), [allSteps, filter])

  // 复用通用播放器：它只认识帧数，不关心帧里是什么
  const player = usePlayer(steps.length, steps)
  const cursor = Math.min(player.cursor, Math.max(steps.length - 1, 0))
  const step = steps[cursor]

  // 深链接里的 step：把帧序号带进 URL，方便"发给别人看第 9 步"
  const initialStep = useRef(decodeStep(searchParams.get('step')))
  const stepApplied = useRef(false)
  useEffect(() => {
    if (!run || stepApplied.current) return
    stepApplied.current = true
    if (initialStep.current > 0 && steps.length > 0) {
      player.jump(Math.min(initialStep.current, steps.length - 1))
    }
    // 只在第一次拿到数据时执行
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [run, steps.length])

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

  // 代码行 → 该行首次执行的那一步。点第 3 行就跳到 return 那一刻。
  const firstStepOfLine = useMemo(() => {
    const map = new Map<number, number>()
    steps.forEach((item, index) => {
      if (!map.has(item.code_line)) map.set(item.code_line, index)
    })
    return map
  }, [steps])
  const jumpableLines = useMemo(() => new Set(firstStepOfLine.keys()), [firstStepOfLine])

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
        default:
          break
      }
    }

    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [toggle, next, prev, first, last])

  return (
    <main className="container-page pb-24">
      <nav aria-label="面包屑" className="flex items-center gap-2 pt-8 text-body-sm text-ink-3">
        <Link to="/functions" className="transition-colors hover:text-ink">
          函数实验室
        </Link>
        <span aria-hidden>/</span>
        <span>{detail?.topic_name ?? '函数调用'}</span>
        <span aria-hidden>/</span>
        <span className="text-ink-2">{detail?.title ?? run?.title ?? slug}</span>
      </nav>

      <header className="mt-6 max-w-[54em]">
        <div className="flex flex-wrap items-baseline gap-3">
          <h1 className="text-display-2 text-ink">{detail?.title ?? run?.title ?? '函数实验'}</h1>
        </div>

        {detail && (
          <>
            <div className="mt-4 flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-canvas-subtle px-2 py-0.5 text-label text-ink-2">
                {detail.topic_name}
              </span>
              <span className="rounded-full bg-success-subtle px-2 py-0.5 text-label text-success-ink">
                {DIFFICULTY_LABEL[detail.difficulty] ?? detail.difficulty}
              </span>
            </div>
            <p className="mt-5 max-w-[36em] text-body-lg text-ink-2">{detail.summary}</p>

            {/* 复制带步骤号的链接：发给别人能直接停在同一帧 */}
            {run && (
              <div className="mt-4 flex flex-wrap items-center gap-2">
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
                      复制此步骤的链接
                    </>
                  )}
                </button>
                <span className="text-[11.5px] text-ink-3">链接里带着当前帧号</span>
              </div>
            )}
          </>
        )}
      </header>

      <FromAlgorithmBanner slug={searchParams.get('from')} />

      <div className="mt-10 grid items-stretch gap-6 lg:min-h-[640px] lg:grid-cols-[minmax(0,1fr)_440px]">
        <div className="space-y-3 lg:sticky lg:top-[84px] lg:self-start">
          {run && step ? (
            <>
              <CallStackStage step={step} />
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
              <p className="px-1 font-mono text-[11px] text-ink-3">
                空格 播放 · ← → 单步 · Home/End 首尾
              </p>
            </>
          ) : (
            <div className="flex min-h-[420px] flex-col items-center justify-center gap-3 rounded-lg border border-line bg-surface px-6 text-center">
              {error ? (
                <>
                  <p className="text-body-sm text-ink">{error}</p>
                  <button
                    type="button"
                    onClick={retry}
                    className="mt-1 rounded-sm bg-ink px-3.5 py-1.5 text-[12px] font-medium text-canvas"
                  >
                    重试
                  </button>
                </>
              ) : (
                <p className="text-body-sm text-ink-3">
                  {loading ? '正在执行演示代码…' : '暂无数据'}
                </p>
              )}
            </div>
          )}
        </div>

        <div className="flex min-h-0 flex-col gap-3 lg:[contain:size]">
          {run && step ? (
            <>
              <StepCard step={step} total={run.total_steps} />
              <CodeView
                className="min-h-[260px] lg:min-h-0 lg:flex-1"
                lines={run.code_lines}
                activeLine={step.code_line}
                filename="demo.py"
                jumpableLines={jumpableLines}
                onLineClick={(line) => {
                  const index = firstStepOfLine.get(line)
                  if (index !== undefined) player.jump(index)
                }}
              />
            </>
          ) : (
            <div className="h-[380px] rounded-md border border-line bg-surface-sunken" aria-hidden />
          )}
        </div>
      </div>

      {/* 讲解：这个实验在看什么 */}
      <section className="mt-16 grid max-w-[1200px] gap-10 border-t border-line pt-12 lg:grid-cols-[200px_1fr]">
        <div>
          <p className="text-label uppercase text-ink-3">观察要点</p>
          <h2 className="mt-3 text-h2 text-ink">该看什么</h2>
        </div>

        <div className="space-y-6">
          <Point title="帧是什么">
            每次调用函数，栈上就多一帧。帧里装着这次调用的参数和局部变量——
            同一函数被多次调用时，每次都是独立的一帧，变量互不干扰。
          </Point>
          <Point title="栈顶就是你此刻停在哪">
            紫色标记的那一帧是栈顶，代码面板里高亮的行也属于它。往下是已经调用了它、
            正在等它返回的帧。
          </Point>
          <Point title="返回不是消失，是交还控制权">
            返回时帧会变绿、显示返回值，停一拍才淡出。这一拍很重要：
            返回值要先交给调用者，帧才真正销毁。
          </Point>
        </div>
      </section>

      <section className="mt-16 max-w-[1200px] border-t border-line pt-12">
        <p className="text-label uppercase text-ink-3">继续</p>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <Link
            to="/functions"
            className="inline-flex items-center gap-2 rounded-sm border border-line bg-surface px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
          >
            <ArrowLeft size={14} /> 返回函数实验室
          </Link>
          <Link
            to="/algorithms"
            className="inline-flex items-center gap-2 rounded-sm px-4 py-2 text-body-sm text-ink-2 transition-colors hover:text-ink"
          >
            去看算法库
          </Link>
        </div>
      </section>

      <RelatedAlgorithms to={`/functions/${slug}`} heading="用到这个概念的算法" />
    </main>
  )
}

function Point({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="border-l-2 border-line pl-4">
      <h3 className="text-h3 text-ink">{title}</h3>
      <p className="mt-2 max-w-[38em] text-body text-ink-2">{children}</p>
    </div>
  )
}

const EVENT_TONE: Record<FunctionStep['event'], string> = {
  call: 'bg-viz-visited/15 text-viz-visited',
  line: 'bg-canvas-subtle text-ink-2',
  return: 'bg-viz-sorted/15 text-viz-sorted',
  done: 'bg-canvas-subtle text-ink-2',
}

function StepCard({ step, total }: { step: FunctionStep; total: number }) {
  const frame = step.state.frames.find((item) => item.id === step.frame_id)

  return (
    <div className="overflow-hidden rounded-md border border-line bg-surface">
      <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="text-body-sm font-medium text-ink">第 {step.step} 步</span>
          <span
            className={cn(
              'inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 font-mono text-[11px]',
              EVENT_TONE[step.event],
            )}
          >
            <span
              className={cn(
                'size-1.5 rounded-full',
                step.event === 'call'
                  ? 'bg-viz-visited'
                  : step.event === 'return'
                    ? 'bg-viz-sorted'
                    : 'bg-ink-3',
              )}
              aria-hidden
            />
            {EVENT_LABEL[step.event]}
          </span>
        </div>
        <span className="tabular font-mono text-data text-ink-3">共 {total} 步</span>
      </div>

      <p className="px-4 py-4 text-body text-ink">{step.description}</p>

      <div className="border-t border-line px-4 py-3">
        <dl className="grid grid-cols-2 gap-2">
          <div className="flex items-baseline justify-between gap-2 rounded-sm bg-canvas-subtle px-2.5 py-1.5">
            <dt className="font-mono text-[11.5px] text-ink-3">当前帧</dt>
            <dd className="truncate font-mono text-[11.5px] text-ink">
              {frame ? (frame.function === '<module>' ? '全局' : `${frame.function}()`) : '—'}
            </dd>
          </div>
          <div className="flex items-baseline justify-between gap-2 rounded-sm bg-canvas-subtle px-2.5 py-1.5">
            <dt className="font-mono text-[11.5px] text-ink-3">栈深</dt>
            <dd className="tabular font-mono text-[11.5px] text-ink">{step.state.frames.length}</dd>
          </div>
        </dl>
      </div>
    </div>
  )
}
