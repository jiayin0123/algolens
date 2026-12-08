import { createContext } from 'react'

export type ThemeMode = 'light' | 'dark' | 'system'
export type ResolvedTheme = 'light' | 'dark'

export interface ThemeContextValue {
  mode: ThemeMode
  resolved: ResolvedTheme
  setMode: (mode: ThemeMode) => void
  cycle: () => void
}

export const STORAGE_KEY = 'algolens-theme'
export const MODE_ORDER: ThemeMode[] = ['light', 'dark', 'system']

export const ThemeContext = createContext<ThemeContextValue | null>(null)

export function systemPrefersDark() {
  return window.matchMedia('(prefers-color-scheme: dark)').matches
}

export function resolveTheme(mode: ThemeMode): ResolvedTheme {
  if (mode === 'system') return systemPrefersDark() ? 'dark' : 'light'
  return mode
}

export function readStoredMode(): ThemeMode {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored === 'light' || stored === 'dark' || stored === 'system') return stored
  } catch {
    /* 隐私模式下 localStorage 不可用 */
  }
  return 'light'
}

/** index.html 里的内联脚本已经在首次绘制前定好了主题，这里直接读回来 */
export function readDomTheme(): ResolvedTheme | null {
  const value = document.documentElement.dataset.theme
  return value === 'dark' || value === 'light' ? value : null
}