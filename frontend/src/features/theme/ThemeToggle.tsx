import { Monitor, Moon, Sun } from 'lucide-react'
import { useTheme } from './useTheme'
import type { ThemeMode } from './theme-context'

const LABEL: Record<ThemeMode, string> = {
  light: '亮色主题',
  dark: '暗色主题',
  system: '跟随系统',
}

const ICON = { light: Sun, dark: Moon, system: Monitor }

export function ThemeToggle() {
  const { mode, cycle } = useTheme()
  const Icon = ICON[mode]
  const next = mode === 'light' ? '暗色' : mode === 'dark' ? '跟随系统' : '亮色'

  return (
    <button
      type="button"
      onClick={cycle}
      title={`${LABEL[mode]} · 点击切换到${next}`}
      aria-label={`当前为${LABEL[mode]}，点击切换到${next}`}
      className="inline-flex size-8 items-center justify-center rounded-sm text-ink-3 transition-colors duration-[var(--dur-base)] hover:bg-surface-hover hover:text-ink active:scale-[0.96]"
    >
      <Icon size={16} strokeWidth={1.75} aria-hidden />
    </button>
  )
}
