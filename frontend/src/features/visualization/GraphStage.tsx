import { useMemo } from 'react'
import { cn } from '../../lib/cn'
import type { GraphState, Step } from '../../types/step'
import { GRAPH_NODE_R, layoutGraph } from './graphLayout'

const LEGEND = [
  { kind: 'pivot', label: '起点', tone: 'bg-viz-pivot' },
  { kind: 'path', label: '已选边', tone: 'bg-accent' },
  { kind: 'active', label: '待处理', tone: 'bg-viz-visited' },
  { kind: 'compare', label: '检查边', tone: 'bg-viz-compare' },
  { kind: 'sorted', label: '已确定', tone: 'bg-viz-sorted' },
]

/** 节点状态 → 配色。状态来自 state.status，高亮来自当前帧的 highlights。 */
const STATUS_TONE: Record<string, string> = {
  unvisited: 'stroke-line-strong fill-surface text-ink-2',
  frontier: 'stroke-viz-visited fill-viz-visited/12 text-viz-visited',
  current: 'stroke-viz-swap fill-viz-swap/12 text-viz-swap',
  visited: 'stroke-viz-sorted fill-viz-sorted/12 text-viz-sorted',
}

export function GraphStage({
  step,
  kinds,
  maxWidth,
  maxHeight,
}: {
  step: Step
  kinds?: string[]
  /** 显示尺寸上限。不传就沿用算法页的"宽度撑满、高度自适应"。
   *  自定义代码区的舞台比算法页窄，传了这两个值才会按框算尺寸。 */
  maxWidth?: number
  maxHeight?: number
}) {
  const state = step.state as GraphState
  const { nodes, edges, status, distances, frontier } = state

  const geometry = useMemo(() => layoutGraph(nodes, edges), [nodes, edges])

  // 显式算出显示宽高。
  //
  // 为什么要算：SVG 的 `max-height: 100%` 在"父容器高度不确定"时会被浏览器
  // 直接忽略（这里父容器只有 max-height），结果图比卡片高，被 overflow-hidden
  // 从顶部裁掉——节点正好在最上面时就"看不见了"。
  //
  // 只在传了上限时启用（自定义代码区）；算法页保持原来的撑满行为不变。
  const display = useMemo(() => {
    if (maxWidth === undefined && maxHeight === undefined) return null
    if (geometry.width === 0) return { width: maxWidth ?? 820, height: maxHeight ?? 440 }

    const ratio = geometry.height / geometry.width
    const widthCap = maxWidth ?? 820
    let width = Math.min(Math.max(geometry.width * 1.35, Math.min(620, widthCap)), widthCap)
    let height = width * ratio
    if (maxHeight !== undefined && height > maxHeight) {
      height = maxHeight
      width = height / ratio
    }
    return { width: Math.round(width), height: Math.round(height) }
  }, [geometry.width, geometry.height, maxWidth, maxHeight])

  // 当前帧里被点名的节点/边（比 status 更"此刻"）
  const hotNodes = new Map<string, string>()
  const hotEdges = new Set<string>()
  for (const highlight of step.highlights) {
    if (highlight.target.startsWith('node:')) {
      hotNodes.set(highlight.target.slice(5), highlight.kind)
    } else if (highlight.target.startsWith('edge:')) {
      hotEdges.add(highlight.target.slice(5))
    }
  }

  const toneOf = (id: string) => {
    const hot = hotNodes.get(id)
    if (hot === 'swap') return 'stroke-viz-swap fill-viz-swap/14 text-viz-swap'
    if (hot === 'compare') return 'stroke-viz-compare fill-viz-compare/14 text-viz-compare'
    if (hot === 'active') return 'stroke-viz-visited fill-viz-visited/14 text-viz-visited'
    if (hot === 'sorted') return 'stroke-viz-sorted fill-viz-sorted/14 text-viz-sorted'
    if (hot === 'pivot') return 'stroke-viz-pivot fill-viz-pivot/14 text-viz-pivot'
    return STATUS_TONE[status[id] ?? 'unvisited'] ?? STATUS_TONE.unvisited
  }

  const isHotEdge = (from: string, to: string) =>
    hotEdges.has(`${from}-${to}`) || hotEdges.has(`${to}-${from}`)

  // 最小生成树里已经选中的边：画粗、用强调色，和"正在检查"区分开
  const treeKeys = new Set(
    (state.tree ?? []).flatMap((edge) => {
      const [a, b] = edge.split('-')
      return [`${a}-${b}`, `${b}-${a}`]
    }),
  )
  const inTree = (from: string, to: string) =>
    treeKeys.has(`${from}-${to}`) || treeKeys.has(`${to}-${from}`)

  const nameOf = (id: string) => nodes.find((node) => node.id === id)?.label ?? id

  // 有距离开关时显示距离表（BFS 是层数，Dijkstra 是距离）
  const showDistances = useMemo(
    () => Object.values(distances).some((value) => value !== null),
    [distances],
  )

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface shadow-panel">
      <div className="flex items-center justify-between gap-4 border-b border-line px-5 py-2.5">
        <div className="flex items-center gap-2.5">
          <span className="text-body-sm font-medium text-ink">图</span>
          <span className="tabular font-mono text-data text-ink-3">
            {nodes.length} 节点 · {edges.length} 边
          </span>
        </div>
        <span className="rounded-full bg-canvas-subtle px-2 py-0.5 font-mono text-[11px] text-ink-2">
          {state.directed ? '有向图' : '无向图'}
        </span>
      </div>

      <div className="flex min-h-[300px] items-center justify-center overflow-x-auto px-3 py-4 lg:max-h-[min(40vh,440px)]">
        {geometry.nodes.length === 0 ? (
          <div className="flex h-40 items-center justify-center rounded-sm border border-dashed border-line font-mono text-[11px] text-ink-3">
            空图
          </div>
        ) : (
          <svg
            viewBox={`0 0 ${geometry.width} ${geometry.height}`}
            className="mx-auto block"
            style={
              display
                ? { width: display.width, height: display.height, maxWidth: '100%' }
                : {
                    // 小图放大到接近舞台宽度，否则几个节点会缩在中间一小块
                    width: Math.min(Math.max(geometry.width * 1.35, 620), 820),
                    maxHeight: '100%',
                    maxWidth: '100%',
                  }
            }
            role="img"
            aria-label={`图，共 ${nodes.length} 个节点`}
          >
            {/* 边先画，节点压上层 */}
            {geometry.edges.map((edge) => {
              const hot = isHotEdge(edge.from, edge.to)
              const chosen = inTree(edge.from, edge.to)
              const midX = (edge.x1 + edge.x2) / 2
              const midY = (edge.y1 + edge.y2) / 2
              const label =
                edge.flow !== null && edge.flow !== undefined
                  ? edge.weight !== null
                    ? `${edge.flow}/${edge.weight}`
                    : String(edge.flow)
                  : edge.weight !== null
                    ? String(edge.weight)
                    : null
              const labelWidth = label ? Math.max(22, label.length * 7 + 8) : 22

              // 端点缩到圆周上，避免线戳进节点里
              const angle = Math.atan2(edge.y2 - edge.y1, edge.x2 - edge.x1)
              const inset = GRAPH_NODE_R + 2
              const x1 = edge.x1 + Math.cos(angle) * inset
              const y1 = edge.y1 + Math.sin(angle) * inset
              const x2 = edge.x2 - Math.cos(angle) * inset
              const y2 = edge.y2 - Math.sin(angle) * inset

              return (
                <g key={`${edge.from}-${edge.to}`}>
                  <line
                    x1={x1}
                    y1={y1}
                    x2={x2}
                    y2={y2}
                    strokeWidth={hot ? 2.5 : chosen ? 3 : 1.5}
                    strokeDasharray={chosen ? undefined : hot ? undefined : undefined}
                    className={cn(
                      'transition-all duration-[var(--dur-base)]',
                      hot
                        ? 'stroke-viz-compare'
                        : chosen
                          ? 'stroke-accent'
                          : 'stroke-line-strong',
                    )}
                  />
                  {/* 权重标签：有木有显眼，取决于边是不是正在被检查 */}
                  {label !== null && (
                    <g>
                      <rect
                        x={midX - labelWidth / 2}
                        y={midY - 8}
                        width={labelWidth}
                        height={16}
                        rx={3}
                        className={cn(
                          'transition-colors duration-[var(--dur-base)]',
                          hot ? 'fill-viz-compare/15' : 'fill-surface',
                        )}
                      />
                      <text
                        x={midX}
                        y={midY}
                        textAnchor="middle"
                        dominantBaseline="central"
                        className={cn(
                          'font-mono text-[11px]',
                          hot ? 'fill-[var(--viz-compare)]' : 'fill-[var(--text-tertiary)]',
                        )}
                      >
                        {label}
                      </text>
                    </g>
                  )}
                </g>
              )
            })}

            {geometry.nodes.map((node) => (
              <g key={node.id} data-graph-node transform={`translate(${node.x},${node.y})`}>
                <circle
                  r={GRAPH_NODE_R}
                  strokeWidth="2"
                  className={cn(
                    'transition-colors duration-[var(--dur-base)]',
                    toneOf(node.id),
                  )}
                />
                <text
                  textAnchor="middle"
                  dominantBaseline="central"
                  className="font-mono text-[15px] font-medium"
                  style={{ fill: 'currentColor' }}
                >
                  {node.label}
                </text>
                {/* 距离角标：贴在节点右上角 */}
                {showDistances && distances[node.id] !== null && (
                  <g transform={`translate(${GRAPH_NODE_R - 6},${-GRAPH_NODE_R + 4})`}>
                    <circle r="9" className="fill-accent" />
                    <text
                      textAnchor="middle"
                      dominantBaseline="central"
                      className="fill-white font-mono text-[10px] font-semibold"
                    >
                      {distances[node.id]}
                    </text>
                  </g>
                )}
              </g>
            ))}
          </svg>
        )}
      </div>

      {/* 待处理集合：这是三个图算法的差异所在，必须显式展示 */}
      {frontier.length > 0 && (
        <div className="border-t border-line px-5 py-3">
          <p className="font-mono text-[10px] tracking-wide text-ink-3">待处理集合</p>
          <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
            {frontier.map((id, index) => (
              <span
                key={`${id}-${index}`}
                className="rounded-[3px] border border-viz-visited/40 bg-viz-visited/10 px-2 py-0.5 font-mono text-[11px] text-viz-visited"
              >
                {nameOf(id)}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* 输出序列：拓扑排序用它累积"谁排在谁前面" */}
      {(state.path?.length ?? 0) > 0 && (
        <div data-graph-path className="border-t border-line px-5 py-3">
          <p className="font-mono text-[10px] tracking-wide text-ink-3">
            输出顺序（{state.path.length} 个）
          </p>
          <div className="mt-1.5 flex flex-wrap items-center gap-1">
            {state.path.map((id, index) => (
              <span key={`${id}-${index}`} className="flex items-center gap-1">
                {index > 0 && (
                  <span className="font-mono text-[10px] text-ink-3" aria-hidden>
                    →
                  </span>
                )}
                <span className="rounded-[3px] border border-accent/40 bg-accent-subtle px-1.5 py-0.5 font-mono text-[11px] text-ink">
                  {nameOf(id)}
                </span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* 最小生成树面板：只在这类算法里出现 */}
      {(state.tree?.length ?? 0) > 0 && (
        <div className="border-t border-line px-5 py-3">
          <div className="flex items-center justify-between">
            <p className="font-mono text-[10px] tracking-wide text-ink-3">已选中的边</p>
            <p className="font-mono text-[10px] text-ink-3">
              {state.tree.length} 条 · 总权重{' '}
              {state.tree.reduce((sum, key) => {
                const [a, b] = key.split('-')
                const edge = edges.find(
                  (e) =>
                    (e.source === a && e.target === b) ||
                    (e.source === b && e.target === a),
                )
                return sum + (edge?.weight ?? 0)
              }, 0)}
            </p>
          </div>
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {state.tree.map((key) => {
              const [a, b] = key.split('-')
              const edge = edges.find(
                (e) =>
                  (e.source === a && e.target === b) ||
                  (e.source === b && e.target === a),
              )
              return (
                <span
                  key={key}
                  className="rounded-[3px] border border-accent/40 bg-accent-subtle px-2 py-0.5 font-mono text-[11px] text-accent"
                >
                  {a}–{b}
                  {edge?.weight != null && (
                    <span className="ml-1 text-ink-3">({edge.weight})</span>
                  )}
                </span>
              )
            })}
          </div>
        </div>
      )}

      {/* 距离表 */}
      {showDistances && (
        <div className="border-t border-line px-5 py-3">
          <p className="font-mono text-[10px] tracking-wide text-ink-3">距离表</p>
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {nodes.map((node) => {
              const value = distances[node.id]
              return (
                <div
                  key={node.id}
                  className="flex items-baseline gap-1 rounded-[3px] border border-line bg-canvas-subtle px-2 py-0.5 font-mono text-[11px]"
                >
                  <span className="text-ink-3">{node.label}</span>
                  <span className="text-ink">{value === null ? '∞' : value}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-4 border-t border-line px-5 py-2.5">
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
