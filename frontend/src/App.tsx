import { Suspense, lazy, useCallback, useEffect, useState } from 'react'
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom'
import { SiteFooter } from './components/layout/SiteFooter'
import { SiteHeader } from './components/layout/SiteHeader'
import { ThemeProvider } from './features/theme/ThemeProvider'
import { AlgorithmPage } from './pages/AlgorithmPage'
import { CatalogPage } from './pages/CatalogPage'
import { DeadlockPage } from './pages/DeadlockPage'
import { FunctionDetailPage } from './pages/FunctionDetailPage'
import { FunctionsPage } from './pages/FunctionsPage'
import { HomePage } from './pages/HomePage'
import { NotFoundPage } from './pages/NotFoundPage'
import { PlaygroundPage } from './pages/PlaygroundPage'
import { ScheduleDetailPage } from './pages/ScheduleDetailPage'
import { SchedulingPage } from './pages/SchedulingPage'

// 命令面板只在用户真正唤起时才需要，而它带着 framer-motion（约 50KB gzip）。
// 拆成独立 chunk：不搜索的人一个字节都不用付。
const CommandPalette = lazy(() =>
  import('./features/search/CommandPalette').then((module) => ({
    default: module.CommandPalette,
  })),
)

/** 路由切换后回到顶部；带 hash 时滚到锚点（跨页面锚点也能用） */
function ScrollManager() {
  const { pathname, hash } = useLocation()

  useEffect(() => {
    if (hash) {
      const target = document.getElementById(hash.slice(1))
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' })
        return
      }
    }
    window.scrollTo(0, 0)
  }, [pathname, hash])

  return null
}

function Shell() {
  const [paletteOpen, setPaletteOpen] = useState(false)

  const openPalette = useCallback(() => setPaletteOpen(true), [])
  const closePalette = useCallback(() => setPaletteOpen(false), [])

  // ⌘K / Ctrl+K 唤起；"/" 也可（但不在输入框里时才生效）
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null
      const typing = Boolean(target?.closest('input, textarea, select, [contenteditable="true"]'))

      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setPaletteOpen((open) => !open)
        return
      }
      if (event.key === '/' && !typing) {
        event.preventDefault()
        setPaletteOpen(true)
      }
    }

    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  // 鼠标移到搜索按钮上就预取，抵消首次打开的加载空档
  const preload = useCallback(() => {
    void import('./features/search/CommandPalette')
  }, [])

  return (
    <>
      <ScrollManager />
      <div className="flex min-h-dvh flex-col">
        <SiteHeader onOpenSearch={openPalette} onPreloadSearch={preload} />
        <div className="flex-1">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/algorithms" element={<CatalogPage />} />
            <Route path="/algorithms/:slug" element={<AlgorithmPage />} />
            <Route path="/functions" element={<FunctionsPage />} />
            <Route path="/functions/:slug" element={<FunctionDetailPage />} />
            <Route path="/scheduling" element={<SchedulingPage />} />
            <Route path="/scheduling/:algo" element={<ScheduleDetailPage />} />
            <Route path="/deadlock" element={<DeadlockPage />} />
            <Route path="/deadlock/:slug" element={<DeadlockPage />} />
            <Route path="/playground" element={<PlaygroundPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </div>
        <SiteFooter />
      </div>

      {paletteOpen && (
        <Suspense fallback={null}>
          <CommandPalette open={paletteOpen} onClose={closePalette} />
        </Suspense>
      )}
    </>
  )
}

export function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Shell />
      </BrowserRouter>
    </ThemeProvider>
  )
}