import { threadColor } from '../../types/deadlock'

interface Props {
  threads: string[]
  waitFor: [string, string][]
  cycle: string[]
  deadlocked: boolean
  height?: number
}

const NODE_R = 30

/**
 * 等待关系图。
 *
 * 节点是**线程**，边是"这个线程在等那个线程放的锁"。
 * 环一旦形成就是死锁——所以环上的节点和边全部转红，
 * 这是整个模块最有说服力的一帧。
 *
 * 布局用固定圆周：线程数最多三个，力导向反而会把结构搅乱。
 * 双向边用二次曲线分开画，否则两条箭头会重叠成一条。
 */
export function WaitForGraph({ threads, waitFor, cycle, deadlocked, height = 240 }: Props) {
  const width = 460
  const cx = width / 2
  const cy = height / 2
  const radius = Math.min(width, height) * 0.32

  const position = new Map<string, { x: number; y: number }>()
  threads.forEach((id, index) => {
    const angle = (2 * Math.PI * index) / threads.length - Math.PI / 2
    position.set(id, {
      x: cx + radius * Math.cos(angle),
      y: cy + radius * Math.sin(angle),
    })
  })

  const cycleEdges = new Set<string>()
  if (cycle.length > 1) {
    for (let i = 0; i < cycle.length; i += 1) {
      const from = cycle[i]
      const to = cycle[(i + 1) % cycle.length]
      cycleEdges.add(`${from}->${to}`)
    }
  }

  return (
    <div className="rounded-md border border-line bg-surface p-3">
      <div className="flex items-baseline justify-between">
        <span className="font-mono text-[10px] tracking-wide text-ink-3">等待关系图</span>
        <span
          className={
            deadlocked
              ? 'rounded-full bg-danger-subtle px-1.5 py-0.5 font-mono text-[10px] text-danger-ink'
              : 'font-mono text-[10px] text-ink-3'
          }
        >
          {deadlocked ? '检测到环 → 死锁' : '无环'}
        </span>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="mt-1 w-full"
        style={{ maxHeight: height }}
        role="img"
        aria-label={deadlocked ? '等待关系图存在环，已死锁' : '等待关系图无环'}
      >
        <defs>
          <marker
            id="arrow-normal"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--text-tertiary)" />
          </marker>
          <marker
            id="arrow-cycle"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--danger)" />
          </marker>
        </defs>

        {/* 边先画，节点压在上层 */}
        {waitFor.map(([waiter, holder]) => {
          const from = position.get(waiter)
          const to = position.get(holder)
          if (!from || !to) return null

          const onCycle = cycleEdges.has(`${waiter}->${holder}`)

          // 沿两节点连线的垂直方向偏移控制点，让双向边分开
          const midX = (from.x + to.x) / 2
          const midY = (from.y + to.y) / 2
          const dx = to.x - from.x
          const dy = to.y - from.y
          const length = Math.hypot(dx, dy) || 1
          const offset = 42
          const controlX = midX - (dy / length) * offset
          const controlY = midY + (dx / length) * offset

          // 把端点缩到圆周外，避免箭头戳进节点
          const startX = from.x + (controlX - from.x) * 0.22
          const startY = from.y + (controlY - from.y) * 0.22
          const endX = to.x + (controlX - to.x) * 0.22
          const endY = to.y + (controlY - to.y) * 0.22

          return (
            <path
              key={`${waiter}-${holder}`}
              data-wait-edge
              data-from={waiter}
              data-to={holder}
              d={`M ${startX} ${startY} Q ${controlX} ${controlY} ${endX} ${endY}`}
              fill="none"
              stroke={onCycle ? 'var(--danger)' : 'var(--text-tertiary)'}
              strokeWidth={onCycle ? 2.25 : 1.5}
              strokeDasharray={onCycle ? undefined : '4 3'}
              markerEnd={onCycle ? 'url(#arrow-cycle)' : 'url(#arrow-normal)'}
            />
          )
        })}

        {/* 线程节点 */}
        {threads.map((id) => {
          const point = position.get(id)
          if (!point) return null
          const onCycle = cycle.includes(id)
          const color = threadColor(id, threads)

          return (
            <g key={id} data-graph-node data-thread={id} transform={`translate(${point.x},${point.y})`}>
              <circle
                r={NODE_R}
                fill={`color-mix(in srgb, ${color} 12%, var(--surface))`}
                stroke={onCycle ? 'var(--danger)' : color}
                strokeWidth={onCycle ? 2.5 : 1.75}
              />
              <text
                textAnchor="middle"
                dominantBaseline="central"
                fill="var(--text)"
                fontSize="13"
                fontFamily="var(--font-mono)"
              >
                {id}
              </text>
            </g>
          )
        })}

        {/* 没有任何等待关系时给一句说明，避免空图看起来像坏了 */}
        {waitFor.length === 0 && (
          <text
            x={cx}
            y={cy}
            textAnchor="middle"
            dominantBaseline="central"
            fill="var(--text-tertiary)"
            fontSize="11"
          >
            暂无等待关系
          </text>
        )}
      </svg>
    </div>
  )
}