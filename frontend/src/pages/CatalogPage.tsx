import { useMemo, useState, type ReactNode } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Search } from 'lucide-react'
import { DifficultyBadge } from '../components/ui/DifficultyBadge'
import {
  CATALOG,
  CATEGORIES,
  categoryOf,
  subcategoriesFor,
  subcategoryName,
  type CatalogItem,
  type CategoryId,
} from '../features/algorithms/catalog'
import { cn } from '../lib/cn'

type Filter = CategoryId | 'all'

const isValidCategory = (value: string | null): value is CategoryId =>
  CATEGORIES.some((category) => category.id === value)

export function CatalogPage() {
  const [searchParams] = useSearchParams()
  const initial = searchParams.get('category')
  const initialFilter: Filter = isValidCategory(initial) ? initial : 'all'
  const initialSub = searchParams.get('sub')
  const [query, setQuery] = useState('')
  // 支持 /algorithms?category=sorting 深链接（命令面板的分类结果就靠它）
  const [filter, setFilter] = useState<Filter>(initialFilter)
  const [subcategory, setSubcategory] = useState<string>(
    initialFilter !== 'all' &&
      initialSub &&
      subcategoriesFor(initialFilter).some((item) => item.id === initialSub)
      ? initialSub
      : 'all',
  )

  const results = useMemo(() => {
    const keyword = query.trim().toLowerCase()
    return CATALOG.filter((item) => {
      if (filter !== 'all' && item.category !== filter) return false
      if (subcategory !== 'all' && item.subcategory !== subcategory) return false
      if (!keyword) return true
      return (
        item.name.includes(keyword) ||
        item.en.toLowerCase().includes(keyword) ||
        item.summary.includes(keyword)
      )
    })
  }, [query, filter, subcategory])

  const availableCount = CATALOG.filter((item) => item.available).length

  return (
    <main className="container-page pb-24">
      <header className="max-w-[44em] pt-14">
        <p className="text-label uppercase text-ink-3">算法库</p>
        <h1 className="mt-3 text-display-2 text-ink">按分类找到要学的那一个</h1>
        <p className="mt-5 text-body-lg text-ink-2">
          共 {CATALOG.length} 个算法，已上线 {availableCount} 个。每一个都配真实执行步骤、同步高亮与可回退的播放器。
        </p>
      </header>

      <div className="mt-10 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-1.5">
          <FilterChip
            active={filter === 'all'}
            onClick={() => {
              setFilter('all')
              setSubcategory('all')
            }}
          >
            全部
            <span className="ml-1.5 tabular font-mono text-[11px] opacity-60">{CATALOG.length}</span>
          </FilterChip>
          {CATEGORIES.map((category) => {
            const count = CATALOG.filter((item) => item.category === category.id).length
            return (
            <FilterChip
              key={category.id}
              active={filter === category.id}
              onClick={() => {
                setFilter(category.id)
                setSubcategory('all')
              }}
            >
                {category.name}
                <span className="ml-1.5 tabular font-mono text-[11px] opacity-60">{count}</span>
              </FilterChip>
            )
          })}
        </div>

        <label className="relative flex w-full items-center sm:w-64">
          <Search size={14} className="absolute left-3 text-ink-3" aria-hidden />
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="搜索算法名或关键词"
            aria-label="搜索算法"
            className="h-9 w-full rounded-sm border border-line bg-surface pl-8.5 pr-3 text-body-sm text-ink outline-none transition-colors placeholder:text-ink-3 focus:border-accent"
          />
        </label>
      </div>

      {filter !== 'all' && subcategoriesFor(filter).length > 1 && (
        <div
          data-subcategory-filter
          className="mt-3 flex flex-wrap items-center gap-1.5"
        >
          <span className="font-mono text-[10px] tracking-wide text-ink-3">专题</span>
          <FilterChip active={subcategory === 'all'} onClick={() => setSubcategory('all')}>
            全部专题
          </FilterChip>
          {subcategoriesFor(filter).map((sub) => {
            const count = CATALOG.filter(
              (item) => item.category === filter && item.subcategory === sub.id,
            ).length
            return (
              <FilterChip
                key={sub.id}
                active={subcategory === sub.id}
                onClick={() => setSubcategory(sub.id)}
              >
                {sub.name}
                <span className="ml-1.5 tabular font-mono text-[11px] opacity-60">{count}</span>
              </FilterChip>
            )
          })}
        </div>
      )}

      {results.length > 0 ? (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {results.map((item) => (
            <AlgorithmCard key={item.slug} item={item} />
          ))}
        </div>
      ) : (
        <div className="mt-8 rounded-md border border-dashed border-line py-20 text-center">
          <p className="text-body text-ink-2">没有匹配的算法</p>
          <p className="mt-1 text-body-sm text-ink-3">换个关键词，或者点「全部」看看完整的清单</p>
          <button
            type="button"
            onClick={() => {
              setQuery('')
              setFilter('all')
              setSubcategory('all')
            }}
            className="mt-5 rounded-sm border border-line px-3.5 py-1.5 text-body-sm text-ink transition-colors hover:border-line-strong"
          >
            清空筛选
          </button>
        </div>
      )}
    </main>
  )
}

function FilterChip({
  active,
  onClick,
  children,
}: {
  active: boolean
  onClick: () => void
  children: ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={cn(
        'inline-flex items-center rounded-full px-3 py-1.5 text-body-sm transition-colors duration-[var(--dur-base)]',
        active
          ? 'bg-ink text-canvas'
          : 'text-ink-2 hover:bg-surface-hover hover:text-ink',
      )}
    >
      {children}
    </button>
  )
}

function AlgorithmCard({ item }: { item: CatalogItem }) {
  const body = (
    <>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-h3 text-ink">{item.name}</h2>
          <p className="mt-0.5 truncate font-mono text-[11px] text-ink-3">{item.en}</p>
          {item.subcategory && (
            <span className="mt-1 inline-block rounded-full bg-canvas-subtle px-2 py-0.5 text-[10px] text-ink-3">
              {categoryOf(item.category).name} · {subcategoryName(item.category, item.subcategory)}
            </span>
          )}
        </div>
        <DifficultyBadge level={item.difficulty} />
      </div>

      <p className="mt-3 line-clamp-2 min-h-[2.6em] text-body-sm text-ink-2">{item.summary}</p>

      <div className="mt-5 flex items-center justify-between border-t border-line pt-3">
        <span className="tabular font-mono text-[11px] text-ink-3">
          {item.time} · {item.space}
        </span>
        {item.available ? (
          <span className="flex items-center gap-1 text-[11px] text-ink">
            学习
            <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
              →
            </span>
          </span>
        ) : (
          <span className="text-[11px] text-ink-3">即将上线</span>
        )}
      </div>
    </>
  )

  // 未上线的算法也做成链接：点进去有一个说明页，而不是一块死区域。
  // 既修掉了"看起来能点却没反应"，也顺带让深链接可用。
  if (!item.available) {
    return (
      <Link
        to={`/algorithms/${item.slug}`}
        data-unavailable
        className="group rounded-md border border-dashed border-line bg-canvas-subtle/60 p-5 transition-colors duration-[var(--dur-base)] hover:border-line-strong hover:bg-canvas-subtle"
      >
        {body}
      </Link>
    )
  }

  return (
    <Link
      to={`/algorithms/${item.slug}`}
      className="group rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
    >
      {body}
    </Link>
  )
}
