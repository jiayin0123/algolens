import { Link } from 'react-router-dom'
import { LogoMark } from './LogoMark'

const LINKS = [
  { to: '/algorithms', label: '算法库' },
  { to: '/#demo', label: '运行演示' },
  { to: '/#principles', label: '设计原则' },
]

export function SiteFooter() {
  return (
    <footer id="about" className="border-t border-line bg-canvas">
      <div className="container-page py-14">
        <div className="grid gap-10 md:grid-cols-[1.7fr_1fr_1fr]">
          <div>
            <div className="flex items-center gap-2.5 text-ink">
              <LogoMark size={20} />
              <span className="text-[15px] font-semibold tracking-[-0.015em]">AlgoLens</span>
            </div>
            <p className="mt-4 max-w-[30em] text-body-sm text-ink-2">
              交互式算法学习与可视化平台。让每一次比较、交换与回溯都能被看见——
              不只是看动画，而是看懂它为什么这样动。
            </p>
          </div>

          <nav aria-label="页脚导航">
            <h2 className="text-label uppercase text-ink-3">产品</h2>
            <ul className="mt-4 space-y-2.5">
              {LINKS.map((link) => (
                <li key={link.to}>
                  <Link
                    to={link.to}
                    className="rounded-sm text-body-sm text-ink-2 transition-colors duration-[var(--dur-base)] hover:text-ink"
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <div>
            <h2 className="text-label uppercase text-ink-3">技术</h2>
            <p className="mt-4 text-body-sm leading-7 text-ink-2">
              React 19 · TypeScript
              <br />
              Vite · Tailwind v4
              <br />
              FastAPI · Python
            </p>
          </div>
        </div>
      </div>

      <div className="border-t border-line">
        <div className="container-page flex flex-col gap-2 py-5 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-body-sm text-ink-3">© 2026 AlgoLens · 课程项目 · 设计与实现均为原创</p>
          <p className="font-mono text-data text-ink-3">Built with intent, not templates.</p>
        </div>
      </div>
    </footer>
  )
}
