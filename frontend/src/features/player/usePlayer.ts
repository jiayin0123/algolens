import { useCallback, useEffect, useReducer } from 'react'

export const SPEEDS = [0.5, 1, 1.5, 2, 3] as const
export type Speed = (typeof SPEEDS)[number]

/** 1× 时每一步停留的毫秒数 */
const BASE_DURATION = 560

interface PlayerState {
  cursor: number
  total: number
  playing: boolean
  speed: Speed
}

type Action =
  | { type: 'reset'; total: number }
  | { type: 'next' }
  | { type: 'prev' }
  | { type: 'first' }
  | { type: 'last' }
  | { type: 'jump'; cursor: number }
  | { type: 'toggle' }
  | { type: 'pause' }
  | { type: 'speed'; speed: Speed }

const clamp = (value: number, min: number, max: number) => Math.min(Math.max(value, min), max)

function reducer(state: PlayerState, action: Action): PlayerState {
  switch (action.type) {
    case 'reset':
      return { ...state, cursor: 0, total: action.total, playing: false }

    case 'next':
      if (state.cursor >= state.total - 1) return { ...state, playing: false }
      return { ...state, cursor: state.cursor + 1 }

    case 'prev':
      return { ...state, cursor: Math.max(0, state.cursor - 1), playing: false }

    case 'first':
      return { ...state, cursor: 0, playing: false }

    case 'last':
      return { ...state, cursor: Math.max(0, state.total - 1), playing: false }

    case 'jump':
      return { ...state, cursor: clamp(action.cursor, 0, state.total - 1), playing: false }

    case 'toggle':
      // 停在最后一帧时按播放 = 从头重播
      if (!state.playing && state.cursor >= state.total - 1) {
        return { ...state, cursor: 0, playing: true }
      }
      return { ...state, playing: !state.playing }

    case 'pause':
      return { ...state, playing: false }

    case 'speed':
      return { ...state, speed: action.speed }

    default:
      return state
  }
}

/**
 * 通用播放器：只认识"帧数"和"游标"，不认识任何具体算法。
 * 自动播放由一个 rAF 时钟驱动；单步 / 回退 / 跳转都是对游标的同步操作，
 * 所以回退永远是常数时间，不需要重放算法。
 */
export function usePlayer(total: number, resetKey?: unknown) {
  const [state, dispatch] = useReducer(reducer, {
    cursor: 0,
    total,
    playing: false,
    speed: 1,
  })

  // 帧数变了、或换了另一份运行结果 → 回到第一帧
  useEffect(() => {
    dispatch({ type: 'reset', total })
  }, [total, resetKey])

  const duration = BASE_DURATION / state.speed

  useEffect(() => {
    if (!state.playing) return
    let frame = 0
    let last = performance.now()

    const tick = (now: number) => {
      if (now - last >= duration) {
        last = now
        dispatch({ type: 'next' })
      }
      frame = requestAnimationFrame(tick)
    }

    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [state.playing, duration])

  const next = useCallback(() => dispatch({ type: 'next' }), [])
  const prev = useCallback(() => dispatch({ type: 'prev' }), [])
  const first = useCallback(() => dispatch({ type: 'first' }), [])
  const last = useCallback(() => dispatch({ type: 'last' }), [])
  const jump = useCallback((cursor: number) => dispatch({ type: 'jump', cursor }), [])
  const toggle = useCallback(() => dispatch({ type: 'toggle' }), [])
  const pause = useCallback(() => dispatch({ type: 'pause' }), [])
  const setSpeed = useCallback((speed: Speed) => dispatch({ type: 'speed', speed }), [])

  return {
    cursor: Math.min(state.cursor, Math.max(total - 1, 0)),
    total,
    playing: state.playing,
    speed: state.speed,
    duration,
    atStart: state.cursor === 0,
    atEnd: state.cursor >= total - 1,
    next,
    prev,
    first,
    last,
    jump,
    toggle,
    pause,
    setSpeed,
  }
}
