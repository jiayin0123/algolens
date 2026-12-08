import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

export function NotFoundPage() {
  return (
    <main className="container-page flex min-h-[60vh] flex-col justify-center py-24">
      <p className="text-label uppercase text-ink-3">404</p>
      <h1 className="mt-3 text-display-2 text-ink">这页不存在</h1>
      <p className="mt-4 max-w-[32em] text-body-lg text-ink-2">
        链接可能过期了，或者这个页面还没做出来。
      </p>
      <div className="mt-8 flex flex-wrap gap-3">
        <Link
          to="/algorithms"
          className="inline-flex items-center gap-2 rounded-sm bg-ink px-4 py-2 text-body-sm font-medium text-canvas"
        >
          去算法库
        </Link>
        <Link
          to="/"
          className="inline-flex items-center gap-2 rounded-sm border border-line px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
        >
          <ArrowLeft size={14} /> 回首页
        </Link>
      </div>
    </main>
  )
}
