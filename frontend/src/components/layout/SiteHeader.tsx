import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Menu, Search, X } from 'lucide-react'
import { ThemeToggle } from '../../features/theme/ThemeToggle'
import { cn } from '../../lib/cn'
import { LogoMark } from './LogoMark'

const NAV = [
  { to: '/algorithms', label: '算法库', matches: ['/algorithms'] },
  { to: '/playground', label: '自定义代码', matches: ['/playground'] },
  { to: '/functions', label: '函数实验室', matches: ['/functions'] },
  // 调度和死锁同属进程管理，合并成一个入口，避免顶级导航越挂越多
  { to: '/scheduling', label: '进程管理', matches: ['/scheduling', '/deadlock'] },
] as const

export function SiteHeader({
  onOpenSearch,
  onPreloadSearch,
}: {
  onOpenSearch?: () => void
  onPreloadSearch?: () => void
}) {
  const { pathname } = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-canvas/80 backdrop-blur-md">
      <div className="container-page flex h-16 items-center justify-between gap-6">
        <div className="flex items-center gap-9">
          <Link
            to="/"
            onClick={() => setMenuOpen(false)}
            className="flex items-center gap-2.5 rounded-sm text-ink"
            aria-label="AlgoLens 首页"
          >
            <LogoMark />
            <span className="text-[15px] font-semibold tracking-[-0.015em]">AlgoLens</span>
          </Link>

          <nav className="hidden items-center gap-0.5 md:flex" aria-label="主导航">
            {NAV.map((item) => {
              const active = item.matches.some((prefix) => pathname.startsWith(prefix))
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  aria-current={active ? 'page' : undefined}
                  className={cn(
                    'rounded-sm px-3 py-1.5 text-body-sm transition-colors duration-[var(--dur-base)] hover:bg-surface-hover',
                    active ? 'text-ink' : 'text-ink-2 hover:text-ink',
                  )}
                >
                  {item.label}
                </Link>
              )
            })}
          </nav>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={onOpenSearch}
            onMouseEnter={onPreloadSearch}
            onFocus={onPreloadSearch}
            aria-label="搜索算法（Ctrl K）"
            className="flex h-8 items-center gap-2 rounded-sm border border-line px-2.5 text-ink-3 transition-colors duration-[var(--dur-base)] hover:border-line-strong hover:text-ink"
          >
            <Search size={13} aria-hidden />
            <span className="hidden text-[12px] sm:inline">搜索</span>
            <kbd className="hidden rounded-[3px] border border-line px-1 font-mono text-[10px] md:inline">
              ⌘K
            </kbd>
          </button>
          <ThemeToggle />
          <button
            type="button"
            onClick={() => setMenuOpen((open) => !open)}
            aria-label={menuOpen ? '关闭主导航' : '打开主导航'}
            aria-expanded={menuOpen}
            aria-controls="mobile-nav"
            className="inline-flex size-8 items-center justify-center rounded-sm border border-line text-ink-3 transition-colors hover:border-line-strong hover:text-ink md:hidden"
          >
            {menuOpen ? <X size={15} aria-hidden /> : <Menu size={15} aria-hidden />}
          </button>
        </div>
      </div>

      {menuOpen && (
        <nav
          id="mobile-nav"
          aria-label="移动端主导航"
          className="border-t border-line bg-canvas/95 md:hidden"
        >
          <div className="container-page grid gap-1 py-3">
            {NAV.map((item) => {
              const active = item.matches.some((prefix) => pathname.startsWith(prefix))
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setMenuOpen(false)}
                  aria-current={active ? 'page' : undefined}
                  className={cn(
                    'flex items-center justify-between rounded-sm px-3 py-2.5 text-body-sm transition-colors',
                    active ? 'bg-surface text-ink' : 'text-ink-2 hover:bg-surface-hover hover:text-ink',
                  )}
                >
                  {item.label}
                  {active && <span className="size-1.5 rounded-full bg-accent" aria-hidden />}
                </Link>
              )
            })}
          </div>
        </nav>
      )}
    </header>
  )
}
