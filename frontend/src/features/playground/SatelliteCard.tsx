import type { PlaygroundView } from '../../types/playground'
import { formatCell, type State } from '../../types/step'
import { cn } from '../../lib/cn'

const KIND_LABEL: Record<string, string> = {
  array: '数组',
  matrix: '表',
  graph: '图',
  tree: '树',
  'linked-list': '链表',
  stack: '栈',
  queue: '队列',
  set: '集合',
  text: '字符串',
}

const MAX_CHIPS = 10

function chips(items: (string | number | boolean)[], mark?: { index: number; label: string }) {
  return (
    <div className="flex flex-wrap items-center gap-1">
      {items.slice(0, MAX_CHIPS).map((item, index) => (
        <span key={index} className="relative inline-flex flex-col items-center">
          <span
            className={cn(
              'inline-flex h-5 min-w-5 items-center justify-center rounded-[3px] border px-1 font-mono text-[10.5px]',
              mark?.index === index
                ? 'border-viz-visited/60 bg-viz-visited/12 text-ink'
                : 'border-line bg-canvas-subtle text-ink-2',
            )}
          >
            {formatCell(item)}
          </span>
          {mark?.index === index && (
            <span className="mt-0.5 font-mono text-[9px] text-viz-visited">{mark.label}</span>
          )}
        </span>
      ))}
      {items.length > MAX_CHIPS && (
        <span className="font-mono text-[10px] text-ink-3">+{items.length - MAX_CHIPS}</span>
      )}
    </div>
  )
}

function Preview({ state }: { state: State }) {
  switch (state.kind) {
    case 'array':
      return chips(state.items)
    case 'stack':
      return state.items.length === 0
        ? <span className="font-mono text-[10.5px] text-ink-3">空栈</span>
        : chips(state.items, { index: state.items.length - 1, label: '顶' })
    case 'queue':
      return state.items.length === 0
        ? <span className="font-mono text-[10.5px] text-ink-3">空队列</span>
        : chips(state.items, { index: 0, label: '首' })
    case 'set':
      return state.items.length === 0
        ? <span className="font-mono text-[10.5px] text-ink-3">空集合</span>
        : chips(state.items)
    case 'text':
      return (
        <span className="truncate font-mono text-[10.5px] text-ink-2">
          {state.chars.length ? `"${state.chars.join('')}"` : '空字符串'}
          <span className="ml-1 text-ink-3">{state.chars.length} 字符</span>
        </span>
      )
    case 'matrix':
      return (
        <span className="flex items-center gap-2">
          <span className="font-mono text-[10.5px] text-ink-2">
            {state.rows.length} × {Math.max(...state.rows.map((row) => row.length), 0)}
          </span>
          <span className="truncate font-mono text-[10px] text-ink-3">
            {state.rows[0]?.slice(0, 4).map((cell) => formatCell(cell)).join('  ') ?? ''}
            {(state.rows[0]?.length ?? 0) > 4 ? ' …' : ''}
          </span>
        </span>
      )
    case 'tree':
      return (
        <span className="font-mono text-[10.5px] text-ink-2">
          {state.nodes.length} 个节点 · 点开看
        </span>
      )
    case 'graph':
      return (
        <span className="font-mono text-[10.5px] text-ink-2">
          {state.nodes.length} 节点 / {state.edges.length} 边 · 点开看
        </span>
      )
    case 'linked-list':
      return (
        <span className="font-mono text-[10.5px] text-ink-2">
          {state.nodes.length} 个节点 · 点开看
        </span>
      )
    default:
      return null
  }
}

/**
 * 卫星卡：主舞台之外还值得看一眼的东西（队列、已访问集合、当前元素…）。
 *
 * 存在的理由：只挑一个变量画时，`queue` / `seen` 永远输给 `adj`，
 * BFS 的一半数据就消失了。并列出来，点一下就能换成主舞台——
 * 歧义交给用户，比猜错强。
 */
export function SatelliteCard({
  view,
  onPromote,
}: {
  view: PlaygroundView
  onPromote: () => void
}) {
  return (
    <button
      type="button"
      data-satellite={view.name}
      onClick={onPromote}
      title={`把 ${view.name} 升成主舞台`}
      className="group w-full min-w-0 rounded-md border border-line bg-surface px-3 py-2 text-left transition-colors hover:border-line-strong hover:bg-surface-hover"
    >
      <div className="flex items-baseline justify-between gap-2">
        <span className="truncate font-mono text-[11px] text-ink-2">{view.name}</span>
        <span className="shrink-0 rounded-full bg-canvas-subtle px-1.5 py-0.5 font-mono text-[9.5px] text-ink-3">
          {KIND_LABEL[view.state.kind] ?? view.state.kind}
        </span>
      </div>
      <div className="mt-1 min-w-0">
        <Preview state={view.state} />
      </div>
    </button>
  )
}
