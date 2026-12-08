import { useCallback, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react'
import { cn } from '../../lib/cn'
import { SPEEDS, type Speed } from './usePlayer'

interface PlaybackBarProps {
  cursor: number
  total: number
  playing: boolean
  speed: Speed
  duration: number
  onToggle: () => void
  onPrev: () => void
  onNext: () => void
  onReset: () => void
  onJump: (cursor: number) => void
  onSpeed: (speed: Speed) => void
}

export function PlaybackBar({
  cursor,
  total,
  playing,
  speed,
  duration,
  onToggle,
  onPrev,
  onNext,
  onReset,
  onJump,
  onSpeed,
}: PlaybackBarProps) {
  const trackRef = useRef<HTMLDivElement>(null)
  const [dragging, setDragging] = useState(false)

  const seek = useCallback(
    (clientX: number) => {
      const rect = trackRef.current?.getBoundingClientRect()
      if (!rect) return
      const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width))
      onJump(Math.round(ratio * (total - 1)))
    },
    [onJump, total],
  )

  const progress = total > 1 ? cursor / (total - 1) : 0

  return (
    <div className="rounded-md border border-line bg-surface">
      <div className="flex items-center gap-2 px-3 py-2.5">
        <div className="flex items-center gap-0.5">
          <button
            type="button"
            onClick={onPrev}
            disabled={cursor === 0}
            aria-label="上一步"
            className="inline-flex size-8 items-center justify-center rounded-sm text-ink-3 transition-colors duration-[var(--dur-base)] hover:bg-surface-hover hover:text-ink disabled:pointer-events-none disabled:opacity-35"
          >
            <ChevronLeft size={17} strokeWidth={1.9} />
          </button>

          {/* 播放键 + 倒计时环 */}
          <button
            type="button"
            onClick={onToggle}
            aria-label={playing ? '暂停' : '播放'}
            className="relative inline-flex size-10 items-center justify-center rounded-full bg-ink text-canvas transition-transform duration-[var(--dur-base)] hover:bg-ink/90 active:scale-95"
          >
            <svg
              className="pointer-events-none absolute inset-0 size-10 -rotate-90"
              viewBox="0 0 40 40"
              aria-hidden
            >
              <circle
                cx="20"
                cy="20"
                r="18.5"
                fill="none"
                stroke="var(--accent)"
                strokeWidth="2"
                strokeLinecap="round"
                strokeDasharray="116.24"
                className={cn('player-ring', playing ? 'opacity-100' : 'opacity-0')}
                key={`${cursor}-${playing}`}
                style={
                  playing
                    ? { animation: `player-countdown ${duration}ms linear forwards` }
                    : undefined
                }
              />
            </svg>
            {playing ? (
              <Pause size={14} fill="currentColor" aria-hidden />
            ) : (
              <Play size={14} fill="currentColor" className="translate-x-px" aria-hidden />
            )}
          </button>

          <button
            type="button"
            onClick={onNext}
            disabled={cursor >= total - 1}
            aria-label="下一步"
            className="inline-flex size-8 items-center justify-center rounded-sm text-ink-3 transition-colors duration-[var(--dur-base)] hover:bg-surface-hover hover:text-ink disabled:pointer-events-none disabled:opacity-35"
          >
            <ChevronRight size={17} strokeWidth={1.9} />
          </button>
        </div>

        <div className="ml-auto flex items-center gap-2">
          <div
            className="flex items-center rounded-sm bg-canvas-subtle p-0.5"
            role="group"
            aria-label="播放速度"
          >
            {SPEEDS.map((value) => (
              <button
                key={value}
                type="button"
                onClick={() => onSpeed(value)}
                aria-pressed={speed === value}
                className={cn(
                  'tabular rounded-[4px] px-2 py-1 font-mono text-[11px] transition-colors duration-[var(--dur-fast)]',
                  speed === value
                    ? 'bg-surface text-ink shadow-soft'
                    : 'text-ink-3 hover:text-ink',
                )}
              >
                {value}×
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={onReset}
            aria-label="重置到第一步"
            className="inline-flex size-8 items-center justify-center rounded-sm text-ink-3 transition-colors duration-[var(--dur-base)] hover:bg-surface-hover hover:text-ink active:scale-95"
          >
            <RotateCcw size={14} strokeWidth={1.9} />
          </button>
        </div>
      </div>

      <div className="flex items-center gap-3 border-t border-line px-3 py-2.5">
        <div
          ref={trackRef}
          role="slider"
          tabIndex={0}
          aria-label="播放进度"
          aria-valuemin={1}
          aria-valuemax={total}
          aria-valuenow={cursor + 1}
          onPointerDown={(event) => {
            event.currentTarget.setPointerCapture(event.pointerId)
            setDragging(true)
            seek(event.clientX)
          }}
          onPointerMove={(event) => {
            if (dragging) seek(event.clientX)
          }}
          onPointerUp={(event) => {
            setDragging(false)
            event.currentTarget.releasePointerCapture(event.pointerId)
          }}
          onKeyDown={(event) => {
            if (event.key === 'ArrowLeft') {
              event.preventDefault()
              onPrev()
            } else if (event.key === 'ArrowRight') {
              event.preventDefault()
              onNext()
            }
          }}
          className="group relative flex h-4 flex-1 cursor-pointer items-center touch-none"
        >
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-line">
            <div
              className="h-full rounded-full bg-ink transition-[width] duration-100"
              style={{ width: `${progress * 100}%` }}
            />
          </div>
          <div
            className={cn(
              'absolute size-3 -translate-x-1/2 rounded-full border-2 border-surface bg-ink transition-transform duration-[var(--dur-fast)]',
              dragging ? 'scale-125' : 'group-hover:scale-110',
            )}
            style={{ left: `${progress * 100}%` }}
          />
        </div>

        <span className="tabular shrink-0 font-mono text-data text-ink-3">
          <span className="text-ink">{cursor + 1}</span> / {total}
        </span>
      </div>
    </div>
  )
}
