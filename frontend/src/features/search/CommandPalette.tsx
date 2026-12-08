import { useEffect, useMemo, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { useNavigate } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { CornerDownLeft, Search } from 'lucide-react'
import { CATALOG, CATEGORIES, type CatalogItem } from '../../features/algorithms/catalog'
import { cn } from '../../lib/cn'

interface Result {
  key: string
  label: string
  hint: string
  to: string
  kind: 'algorithm' | 'category'
  available?: boolean
}

function buildResults(query: string): Result[] {
  const keyword = query.trim().toLowerCase()
  const matches = (text: string) => text.toLowerCase().includes(keyword)

  const algorithms: Result[] = CATALOG.filter((item: CatalogItem) => {
    if (!keyword) return true
    return matches(item.name) || matches(item.en) || matches(item.summary) || matches(item.slug)
  }).map((item) => ({
    key: `algo:${item.slug}`,
    label: item.name,
    hint: item.available ? item.summary : `即将上线 · ${item.summary}`,
    to: `/algorithms/${item.slug}`,
    kind: 'algorithm',
    available: item.available,
  }))

  const categories: Result[] = CATEGORIES.filter(
    (category) => keyword && (matches(category.name) || matches(category.en)),
  ).map((category) => ({
    key: `cat:${category.id}`,
    label: `${category.name} · ${category.en}`,
    hint: '按分类浏览',
    to: `/algorithms?category=${category.id}`,
    kind: 'category',
  }))

  return [...categories, ...algorithms].slice(0, 9)
}

/** 只在打开时挂载——状态天然干净，不需要在 effect 里去重置 */
function PalettePanel({ onClose }: { onClose: () => void }) {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [active, setActive] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)
  const listRef = useRef<HTMLDivElement>(null)

  const results = useMemo(() => buildResults(query), [query])
  // 结果数量变化时把选中项夹回有效范围，避免越界
  const cursor = Math.min(active, Math.max(results.length - 1, 0))

  useEffect(() => {
    const timer = window.setTimeout(() => inputRef.current?.focus(), 40)
    return () => window.clearTimeout(timer)
  }, [])

  useEffect(() => {
    const list = listRef.current
    const row = list?.querySelector<HTMLElement>(`[data-index="${cursor}"]`)
    row?.scrollIntoView({ block: 'nearest' })
  }, [cursor])

  const go = (result: Result | undefined) => {
    if (!result) return
    onClose()
    navigate(result.to)
  }

  const onKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setActive(results.length === 0 ? 0 : (cursor + 1) % results.length)
    } else if (event.key === 'ArrowUp') {
      event.preventDefault()
      setActive(results.length === 0 ? 0 : (cursor - 1 + results.length) % results.length)
    } else if (event.key === 'Enter') {
      event.preventDefault()
      go(results[cursor])
    } else if (event.key === 'Escape') {
      event.preventDefault()
      onClose()
    }
  }

  return (
    <motion.div
      className="fixed inset-0 z-50 flex items-start justify-center px-4 pt-[12vh]"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.16 }}
    >
      <div className="absolute inset-0 bg-canvas/70 backdrop-blur-[3px]" onClick={onClose} aria-hidden />

      <motion.div
        role="dialog"
        aria-modal="true"
        aria-label="搜索算法"
        initial={{ opacity: 0, y: -8, scale: 0.99 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, y: -4, scale: 0.995 }}
        transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
        onKeyDown={onKeyDown}
        className="relative w-full max-w-[560px] overflow-hidden rounded-lg border border-line bg-surface shadow-float"
      >
        <div className="flex items-center gap-2.5 border-b border-line px-4">
          <Search size={15} className="shrink-0 text-ink-3" aria-hidden />
          <input
            ref={inputRef}
            value={query}
            onChange={(event) => {
              // 选中项在改动它的那个事件里重置，而不是事后用 effect 追
              setQuery(event.target.value)
              setActive(0)
            }}
            placeholder="搜索算法、分类…"
            aria-label="搜索算法或分类"
            autoComplete="off"
            spellCheck={false}
            className="h-12 w-full bg-transparent text-[15px] text-ink outline-none placeholder:text-ink-3"
          />
          <kbd className="hidden shrink-0 rounded-[4px] border border-line px-1.5 py-0.5 font-mono text-[10px] text-ink-3 sm:block">
            Esc
          </kbd>
        </div>

        <div ref={listRef} className="max-h-[46vh] overflow-auto py-1.5">
          {results.length === 0 ? (
            <p className="px-4 py-8 text-center text-body-sm text-ink-3">没有匹配的结果</p>
          ) : (
            results.map((result, index) => (
              <button
                key={result.key}
                type="button"
                data-index={index}
                onMouseEnter={() => setActive(index)}
                onClick={() => go(result)}
                className={cn(
                  'flex w-full items-center gap-3 px-4 py-2.5 text-left transition-colors',
                  index === cursor ? 'bg-canvas-subtle' : 'hover:bg-canvas-subtle/60',
                )}
              >
                <span
                  className={cn(
                    'size-1.5 shrink-0 rounded-full',
                    result.kind === 'category'
                      ? 'bg-ink-3'
                      : result.available
                        ? 'bg-success'
                        : 'bg-line-strong',
                  )}
                  aria-hidden
                />
                <span className="min-w-0 flex-1">
                  <span className="block truncate text-body-sm text-ink">{result.label}</span>
                  <span className="block truncate text-[11.5px] text-ink-3">{result.hint}</span>
                </span>
                {index === cursor && (
                  <CornerDownLeft size={13} className="shrink-0 text-ink-3" aria-hidden />
                )}
              </button>
            ))
          )}
        </div>

        <div className="flex items-center justify-between border-t border-line px-4 py-2">
          <span className="text-[11px] text-ink-3">↑↓ 选择 · ⏎ 打开</span>
          <span className="text-[11px] text-ink-3">{results.length} 个结果</span>
        </div>
      </motion.div>
    </motion.div>
  )
}

export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  if (typeof document === 'undefined') return null

  return createPortal(
    <AnimatePresence>{open && <PalettePanel onClose={onClose} />}</AnimatePresence>,
    document.body,
  )
}