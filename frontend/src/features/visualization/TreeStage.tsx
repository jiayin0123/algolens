import { useMemo } from 'react'
import { cn } from '../../lib/cn'
import type { Cell, Step, TreeState } from '../../types/step'
import { layoutTree, TREE_NODE_R } from './treeLayout'

const LEGEND = [
  { kind: 'active', label: '插入', tone: 'bg-viz-visited' },
  { kind: 'compare', label: '比较', tone: 'bg-viz-compare' },
  { kind: 'swap', label: '交换', tone: 'bg-viz-swap' },
  { kind: 'pivot', label: '访问', tone: 'bg-viz-pivot' },
  { kind: 'sorted', label: '到位', tone: 'bg-viz-sorted' },
]

export function TreeStage({
  step,
  kinds,
  title,
  hint,
}: {
  step: Step
  kinds?: string[]
  title?: string
  hint?: string
}) {
  const state = step.state as TreeState
  const { nodes, root, layout, array } = state
  const hasColors = nodes.some((node) => node.color === 'red' || node.color === 'black')
  const heading = title ?? (hasColors ? '红黑树' : layout === 'level' ? '堆（大顶堆）' : '二叉搜索树')
  const subtitle =
    hint ?? (hasColors ? '左小右大 · 红黑性质' : layout === 'level' ? '完全二叉树 · 按层' : '左小右大 · 中序布局')

  const geometry = useMemo(() => layoutTree(nodes, root, layout), [nodes, root, layout])

  const byId = new Map(nodes.map((node) => [node.id, node]))
  const toneOf = (href: string) => {
    const id = href.startsWith('node:') ? href.slice(5) : href
    const kindsHere = step.highlights.filter((h) => h.target === `node:${id}`).map((h) => h.kind)
    if (kindsHere.includes('swap')) return 'stroke-viz-swap fill-viz-swap/12 text-viz-swap'
    if (kindsHere.includes('compare')) return 'stroke-viz-compare fill-viz-compare/12 text-viz-compare'
    if (kindsHere.includes('pivot')) return 'stroke-viz-pivot fill-viz-pivot/12 text-viz-pivot'
    if (kindsHere.includes('active')) return 'stroke-viz-visited fill-viz-visited/12 text-viz-visited'
    if (kindsHere.includes('sorted')) return 'stroke-viz-sorted fill-viz-sorted/12 text-viz-sorted'
    return 'stroke-line-strong fill-surface text-ink'
  }
  const ringOf = (id: string) => {
    const kindsHere = step.highlights
      .filter((h) => h.target === `node:${id}`)
      .map((h) => h.kind)
    if (kindsHere.includes('swap')) return 'stroke-viz-swap'
    if (kindsHere.includes('compare')) return 'stroke-viz-compare'
    if (kindsHere.includes('pivot')) return 'stroke-viz-pivot'
    if (kindsHere.includes('active')) return 'stroke-viz-visited'
    if (kindsHere.includes('sorted')) return 'stroke-viz-sorted'
    return null
  }

  const padding = 24
  const width = Math.max(geometry.width, 160) + padding * 2
  const height = Math.max(geometry.height, 80) + padding * 2

  // 数组视图：高亮这一帧里被动的那个下标
  const arrayHighlight = useMemo(() => {
    const ids = new Set(
      step.highlights
        .filter((h) => h.kind === 'swap' || h.kind === 'active')
        .map((h) => (h.target.startsWith('node:') ? h.target.slice(5) : '')),
    )
    const indexSet = new Set<number>()
    for (const node of nodes) {
      if (ids.has(node.id)) {
        const index = Number(node.id.slice(1)) - 1
        if (Number.isInteger(index) && index >= 0) indexSet.add(index)
      }
    }
    return indexSet
  }, [step.highlights, nodes])

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">
            {heading}
          </span>
          <span className="tabular font-mono text-data text-ink-3">{nodes.length} 个节点</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {subtitle}
        </span>
      </div>

      <div className="flex min-h-[300px] items-center justify-center overflow-x-auto px-3 py-4">
        {geometry.placed.length === 0 ? (
          <div className="flex h-28 items-center justify-center rounded-sm border border-dashed border-line font-mono text-[11px] text-ink-3">
            空树
          </div>
        ) : (
          <svg
            viewBox={`0 0 ${width} ${height}`}
            className="mx-auto block"
            // 小树（点少的堆）如果按原始尺寸显示，在宽舞台上会很小很空。
            // 给一个最小显示宽度，viewBox 等比放大，节点跟着变大。
            style={{ width: Math.min(Math.max(width, 440), 860), maxWidth: '100%' }}
            role="img"
            aria-label={`${heading}，共 ${nodes.length} 个节点`}
          >
            <g transform={`translate(${padding},${padding})`}>
              {/* 先画边，节点压在上层 */}
              {geometry.edges.map((edge) => (
                <line
                  key={`${edge.from}-${edge.to}`}
                  x1={edge.x1}
                  y1={edge.y1}
                  x2={edge.x2}
                  y2={edge.y2}
                  className="stroke-line-strong"
                  strokeWidth="1.75"
                />
              ))}

              {geometry.placed.map((node) => (
                <g key={node.id} data-tree-node transform={`translate(${node.x},${node.y})`}>
                  {byId.get(node.id)?.color ? (
                    <>
                      <circle
                        r={TREE_NODE_R}
                        strokeWidth="2"
                        className={cn(
                          'transition-colors duration-[var(--dur-base)]',
                          byId.get(node.id)?.color === 'red'
                            ? 'fill-[#dc2626] stroke-[#991b1b]'
                            : 'fill-[#1f2937] stroke-[#0b1220]',
                        )}
                      />
                      {ringOf(node.id) && (
                        <circle
                          r={TREE_NODE_R + 4}
                          fill="none"
                          strokeWidth="2.5"
                          className={ringOf(node.id)!}
                        />
                      )}
                      <text
                        textAnchor="middle"
                        dominantBaseline="central"
                        className="font-mono text-[15px] font-medium"
                        style={{ fill: '#ffffff' }}
                      >
                        {node.value}
                      </text>
                    </>
                  ) : (
                    <>
                      <circle
                        r={TREE_NODE_R}
                        strokeWidth="2"
                        className={cn(
                          'transition-colors duration-[var(--dur-base)]',
                          toneOf(`node:${node.id}`),
                        )}
                      />
                      <text
                        textAnchor="middle"
                        dominantBaseline="central"
                        className="font-mono text-[15px] font-medium"
                        style={{ fill: 'currentColor' }}
                      >
                        {node.value}
                      </text>
                    </>
                  )}
                  {byId.get(node.id)?.badge && (
                    <text
                      x={TREE_NODE_R - 1}
                      y={-TREE_NODE_R + 1}
                      textAnchor="end"
                      dominantBaseline="hanging"
                      className="font-mono text-[9px]"
                      style={{ fill: 'var(--text-tertiary)' }}
                    >
                      {byId.get(node.id)?.badge}
                    </text>
                  )}
                </g>
              ))}
            </g>
          </svg>
        )}
      </div>

      {/* 堆的数组视图：树和数组是同一份数据 */}
      {array && array.length > 0 && (
        <div className="border-t border-line px-5 py-3">
          <div className="flex items-center gap-2">
            <span className="font-mono text-[10px] tracking-wide text-ink-3">数组视图</span>
            <span className="font-mono text-[10px] text-ink-3">左孩子 2i+1 · 右孩子 2i+2</span>
          </div>
          <div className="mt-1.5 flex flex-wrap gap-1">
            {array.map((value: Cell, index: number) => (
              <div key={index} className="flex flex-col items-center">
                <div
                  className={cn(
                    'flex h-7 w-8 items-center justify-center rounded-[3px] border font-mono text-[11px] transition-colors duration-[var(--dur-base)]',
                    arrayHighlight.has(index)
                      ? 'border-viz-swap/50 bg-viz-swap/12 text-viz-swap'
                      : 'border-line bg-canvas-subtle text-ink-2',
                  )}
                >
                  {String(value)}
                </div>
                <span className="mt-0.5 font-mono text-[9px] text-ink-3">{index}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-4 border-t border-line px-5 py-2.5">
        {hasColors && (
          <>
            <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
              <span className="size-2 rounded-full bg-[#dc2626]" aria-hidden />
              红节点
            </span>
            <span className="flex items-center gap-1.5 text-[11px] text-ink-3">
              <span className="size-2 rounded-full bg-[#1f2937]" aria-hidden />
              黑节点
            </span>
          </>
        )}
        {LEGEND.filter((item) => !kinds || kinds.includes(item.kind)).map((item) => (
          <span key={item.label} className="flex items-center gap-1.5 text-[11px] text-ink-3">
            <span className={cn('size-2 rounded-full', item.tone)} aria-hidden />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  )
}
