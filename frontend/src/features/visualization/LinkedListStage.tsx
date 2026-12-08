import { useMemo } from 'react'
import { cn } from '../../lib/cn'
import type { LinkedListState, Step } from '../../types/step'

const NODE_W = 82

const LEGEND = [
  { kind: 'active', label: '新建节点', tone: 'bg-viz-visited' },
  { kind: 'swap', label: '改写指针', tone: 'bg-viz-swap' },
  { kind: 'pivot', label: '读取', tone: 'bg-viz-pivot' },
]

export function LinkedListStage({ step, kinds }: { step: Step; kinds?: string[] }) {
  const state = step.state as LinkedListState
  const { nodes, head, pointers } = state

  // 按 next 串出真实顺序；指针改写后顺序会变，视觉上就能看到链表"掉头"
  const chain = useMemo(() => {
    const byId = new Map(nodes.map((node) => [node.id, node]))
    const order: { id: string; value: string }[] = []
    let cursor = head
    const seen = new Set<string>()
    while (cursor && byId.has(cursor) && !seen.has(cursor)) {
      seen.add(cursor)
      const node = byId.get(cursor)!
      order.push({ id: node.id, value: String(node.value) })
      cursor = node.next
    }
    return order
  }, [nodes, head])

  const idsOfKind = (kind: string) =>
    new Set(
      step.highlights
        .filter((h) => h.kind === kind && h.target.startsWith('node:'))
        .map((h) => h.target.slice(5)),
    )

  const swapped = idsOfKind('swap')
  const active = idsOfKind('active')
  const peeked = idsOfKind('pivot')

  // 指针标签按节点聚合，一个节点上可能同时挂着 prev 和 cur
  const pointersAt = new Map<string, string[]>()
  for (const [name, nodeId] of Object.entries(pointers)) {
    if (!pointersAt.has(nodeId)) pointersAt.set(nodeId, [])
    pointersAt.get(nodeId)!.push(name)
  }

  const toneOf = (id: string) => {
    if (swapped.has(id)) return 'border-viz-swap/60 bg-viz-swap/12 text-viz-swap'
    if (peeked.has(id)) return 'border-viz-pivot/60 bg-viz-pivot/12 text-viz-pivot'
    if (active.has(id)) return 'border-viz-visited/60 bg-viz-visited/12 text-viz-visited'
    return 'border-line-strong bg-surface text-ink'
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">链表</span>
          <span className="tabular font-mono text-data text-ink-3">{chain.length} 个节点</span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          单向 · next 链
        </span>
      </div>

      <div className="flex min-h-[300px] items-center overflow-x-auto px-6 py-7">
        {chain.length === 0 ? (
          <div className="flex h-24 items-center justify-center rounded-sm border border-dashed border-line font-mono text-[11px] text-ink-3">
            空链表
          </div>
        ) : (
          <div className="flex min-w-max items-center gap-0">
            {/* head 入口标记 */}
            <div className="mr-2 flex flex-col items-center">
              <span className="font-mono text-[10px] text-ink-3">head</span>
              <span className="mt-1 text-ink-3" aria-hidden>
                →
              </span>
            </div>

            {chain.map((node, index) => {
              const labels = pointersAt.get(node.id) ?? []
              return (
                <div key={node.id} className="flex items-center">
                  <div className="relative flex flex-col items-center">
                    {/* 指针标签放在节点上方 */}
                    <div className="mb-1 flex h-4 items-end gap-1">
                      {labels.map((name) => (
                        <span
                          key={name}
                          className="rounded-[3px] bg-accent-subtle px-1 font-mono text-[10px] leading-4 text-accent"
                        >
                          {name}
                        </span>
                      ))}
                    </div>

                    <div
                      data-list-node
                      className={cn(
                        'flex flex-col items-center justify-center rounded-[5px] border px-4 py-2.5 transition-colors duration-[var(--dur-base)]',
                        toneOf(node.id),
                      )}
                      style={{ minWidth: NODE_W }}
                    >
                      <span className="font-mono text-[15px]">{node.value}</span>
                    </div>

                    <span className="mt-1 font-mono text-[9.5px] text-ink-3">{index}</span>
                  </div>

                  {/* 箭头：最后一个节点画成 → None */}
                  <span
                    className={cn(
                      'mx-1 mb-4 font-mono text-[13px]',
                      index === chain.length - 1 ? 'text-ink-3' : 'text-line-strong',
                    )}
                    aria-hidden
                  >
                    {index === chain.length - 1 ? '→ ∅' : '→'}
                  </span>
                </div>
              )
            })}
          </div>
        )}
      </div>

      <div className="flex items-center gap-4 border-t border-line px-5 py-2.5">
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