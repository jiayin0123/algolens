import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import {
  MODE_ORDER,
  STORAGE_KEY,
  ThemeContext,
  readDomTheme,
  readStoredMode,
  resolveTheme,
  type ResolvedTheme,
  type ThemeMode,
} from './theme-context'

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setModeState] = useState<ThemeMode>(readStoredMode)
  // 初值直接读 DOM：index.html 的内联脚本已经在首帧前决定好了，不需要 effect 再同步一次
  const [resolved, setResolved] = useState<ResolvedTheme>(
    () => readDomTheme() ?? resolveTheme(readStoredMode()),
  )

  const apply = useCallback((next: ThemeMode) => {
    const nextResolved = resolveTheme(next)
    const root = document.documentElement
    root.classList.add('theme-transition')
    root.dataset.theme = nextResolved
    root.dataset.themeMode = next
    window.setTimeout(() => root.classList.remove('theme-transition'), 220)
    return nextResolved
  }, [])

  const setMode = useCallback(
    (next: ThemeMode) => {
      setModeState(next)
      try {
        localStorage.setItem(STORAGE_KEY, next)
      } catch {
        /* 忽略 */
      }
      setResolved(apply(next))
    },
    [apply],
  )

  const cycle = useCallback(() => {
    setMode(MODE_ORDER[(MODE_ORDER.indexOf(mode) + 1) % MODE_ORDER.length])
  }, [mode, setMode])

  // 跟随系统时监听变化
  useEffect(() => {
    if (mode !== 'system') return
    const media = window.matchMedia('(prefers-color-scheme: dark)')
    const onChange = () => {
      const next = media.matches ? 'dark' : 'light'
      setResolved(next)
      document.documentElement.dataset.theme = next
    }
    media.addEventListener('change', onChange)
    return () => media.removeEventListener('change', onChange)
  }, [mode])

  const value = useMemo(
    () => ({ mode, resolved, setMode, cycle }),
    [mode, resolved, setMode, cycle],
  )

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}