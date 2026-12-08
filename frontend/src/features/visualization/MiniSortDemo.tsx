import { useEffect, useMemo, useRef, useState } from 'react'
import { Pause, Play, RotateCcw } from 'lucide-react'
import { cn } from '../../lib/cn'

const DEMO_INPUT = [42, 17, 63, 8, 91, 35, 74, 26, 55]

type BarState = 'idle' | 'compare' | 'swap' | 'sorted'

interface Frame {
  items: number[]
  compare: readonly [number, number] | null
  swap: readonly [number, number] | null
  /** 下标 >= sortedFrom 的元素已就位；0 表示全部就位 */
  sortedFrom: number
  note: string
}

/** 用真实冒泡排序生成帧序列——演示数据不是摆设，末尾状态一定有序。 */
function buildFrames(input: number[]): Frame[] {
  const a = [...input]
  const n = a.length
  const frames: Frame[] = [
    { items: [...a], compare: null, swap: null, sortedFrom: n, note: '初始数组，开始第一轮冒泡' },
  ]

  let sortedFrom = n
  for (let i = 0; i < n - 1; i++) {
    let swapped = false
    for (let j = 0; j < n - 1 - i; j++) {
      frames.push({
        items: [...a],
        compare: [j, j + 1],
        swap: null,
        sortedFrom,
        note: `比较 a[${j}] = ${a[j]} 与 a[${j + 1}] = ${a[j + 1]}`,
      })
      if (a[j] > a[j + 1]) {
        const left = a[j]
        const right = a[j + 1]
        ;[a[j], a[j + 1]] = [a[j + 1], a[j]]
        frames.push({
          items: [...a],
          compare: null,
          swap: [j, j + 1],
          sortedFrom,
          note: `${left} > ${right}，交换两者`,
        })
        swapped = true
      }
    }

    sortedFrom = n - 1 - i
    frames.push({
      items: [...a],
      compare: null,
      swap: null,
      sortedFrom,
      note: `第 ${i + 1} 轮结束，a[${n - 1 - i}] = ${a[n - 1 - i]} 已就位`,
    })

    if (!swapped) {
      frames.push({
        items: [...a],
        compare: null,
        swap: null,
        sortedFrom: 0,
        note: '本轮没有发生交换，数组已经有序，提前结束',
      })
      break
    }
  }

  frames.push({
    items: [...a],
    compare: null,
    swap: null,
    sortedFrom: 0,
    note: '排序完成，9 个元素全部就位',
  })
  return frames
}

const BAR_COLOR: Record<BarState, string> = {
  idle: 'bg-viz-default',
  compare: 'bg-viz-compare',
  swap: 'bg-viz-swap',
  sorted: 'bg-viz-sorted',
}

export function MiniSortDemo() {
  const frames = useMemo(() => buildFrames(DEMO_INPUT), [])
  const max = useMemo(() => Math.max(...DEMO_INPUT), [])
  const [cursor, setCursor] = useState(0)
  const [playing, setPlaying] = useState(true)
  const reduced = useRef(false)

  useEffect(() => {
    reduced.current = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (reduced.current) setPlaying(false)
  }, [])

  useEffect(() => {
    if (!playing) return
    const atEnd = cursor === frames.length - 1
    const delay = reduced.current ? 1600 : atEnd ? 2600 : 900
    const timer = window.setTimeout(
      () => setCursor((c) => (c + 1) % frames.length),
      delay,
    )
    return () => window.clearTimeout(timer)
  }, [cursor, playing, frames.length])

  const frame = frames[cursor]
  const n = frame.items.length

  const stateOf = (index: number): BarState => {
    if (frame.swap?.includes(index)) return 'swap'
    if (frame.compare?.includes(index)) return 'compare'
    if (index >= frame.sortedFrom) return 'sorted'
    return 'idle'
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      {/* 面板头 */}
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-3">
        <div className="flex items-center gap-2.5">
          <span className="size-1.5 rounded-full bg-success" aria-hidden />
          <span className="text-body-sm font-medium text-ink">实时演示</span>
          <span className="text-body-sm text-ink-3">冒泡排序</span>
        </div>
        <span className="tabular font-mono text-data text-ink-3">
          第 {cursor + 1} / {frames.length} 步
        </span>
      </div>

      {/* 舞台 */}
      <div className="px-6 pt-8 pb-5">
        <div className="relative h-[200px]">
          <div className="absolute inset-x-0 bottom-0 h-px bg-line" aria-hidden />
          {frame.items.map((value, index) => (
            <div
              key={value}
              className={cn(
                'absolute bottom-0 rounded-t-[3px]',
                'transition-[left,height,background-color] duration-[var(--dur-slow)] ease-[var(--ease-out)]',
                BAR_COLOR[stateOf(index)],
              )}
              style={{
                left: `calc(${(index * 100) / n}% + 4px)`,
                width: `calc(${100 / n}% - 8px)`,
                height: `${(value / max) * 100}%`,
              }}
            />
          ))}
        </div>
      </div>

      {/* 说明 + 控制 */}
      <div className="flex items-center justify-between gap-4 border-t border-line px-5 py-3">
        <p className="truncate font-mono text-data text-ink-2" aria-live="off">
          {frame.note}
        </p>
        <div className="flex shrink-0 items-center gap-1">
          <button
            type="button"
            onClick={() => setPlaying((p) => !p)}
            aria-label={playing ? '暂停演示' : '继续演示'}
            className="inline-flex size-8 items-center justify-center rounded-full bg-ink text-canvas transition-transform duration-[var(--dur-base)] hover:bg-ink/90 active:scale-95"
          >
            {playing ? <Pause size={13} fill="currentColor" /> : <Play size={13} fill="currentColor" />}
          </button>
          <button
            type="button"
            onClick={() => {
              setCursor(0)
              setPlaying(false)
            }}
            aria-label="重置演示"
            className="inline-flex size-8 items-center justify-center rounded-sm text-ink-3 transition-colors duration-[var(--dur-base)] hover:bg-surface-hover hover:text-ink active:scale-95"
          >
            <RotateCcw size={14} strokeWidth={1.75} />
          </button>
        </div>
      </div>
    </div>
  )
}
