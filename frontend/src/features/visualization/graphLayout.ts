import type { GraphEdge, GraphNode } from '../../types/step'

export interface PlacedNode {
  id: string
  label: string
  x: number
  y: number
}

export interface PlacedEdge {
  from: string
  to: string
  weight: number | null
  flow: number | null
  x1: number
  y1: number
  x2: number
  y2: number
}

export interface GraphLayout {
  nodes: PlacedNode[]
  edges: PlacedEdge[]
  width: number
  height: number
}

export const GRAPH_NODE_R = 26

const WIDTH = 680
const HEIGHT = 440
const PADDING = GRAPH_NODE_R + 14
const ITERATIONS = 320

/**
 * 图布局：**确定性**力导向。
 *
 * 为什么必须确定：如果每次刷新节点位置都变，学生就无法跟踪"这个节点刚才是怎么被访问的"。
 * 所以这里不用随机初始位置，而是按节点顺序均匀排在圆周上，再迭代松弛。
 * 同一张图 + 同一个节点顺序 → 永远得到同一个布局。
 *
 * 力模型是教科书级的 Fruchterman-Reingold：
 * - 所有节点对之间斥力（避免重叠）
 * - 有边的节点之间引力（让相关的靠拢）
 * - 温度逐轮下降（后期只做微调，避免震荡）
 */
export function layoutGraph(nodes: GraphNode[], edges: GraphEdge[]): GraphLayout {
  const n = nodes.length
  if (n === 0) return { nodes: [], edges: [], width: 0, height: 0 }

  const centerX = WIDTH / 2
  const centerY = HEIGHT / 2
  const startRadius = Math.min(WIDTH, HEIGHT) * 0.32

  // 初始位置：按声明顺序排在圆周上（确定性，不用随机）
  const points = nodes.map((node, index) => {
    const angle = (2 * Math.PI * index) / n - Math.PI / 2
    return {
      id: node.id,
      label: node.label,
      x: centerX + startRadius * Math.cos(angle),
      y: centerY + startRadius * Math.sin(angle),
      dx: 0,
      dy: 0,
    }
  })

  const indexOf = new Map(points.map((point, index) => [point.id, index]))
  const adjacency: [number, number][] = []
  for (const edge of edges) {
    const a = indexOf.get(edge.source)
    const b = indexOf.get(edge.target)
    if (a !== undefined && b !== undefined && a !== b) adjacency.push([a, b])
  }

  // k 是"理想边长"：由画布面积和节点数决定。
// 系数偏大一点（0.85），否则小图会挤在中间，四周留一大片空白。
  const k = Math.sqrt((WIDTH * HEIGHT) / n) * 0.85

  for (let iteration = 0; iteration < ITERATIONS; iteration += 1) {
    const temperature = 1 - iteration / ITERATIONS

    // 斥力：所有节点对互相推开
    for (let i = 0; i < n; i += 1) {
      for (let j = i + 1; j < n; j += 1) {
        const deltaX = points[i].x - points[j].x
        const deltaY = points[i].y - points[j].y
        const distance = Math.hypot(deltaX, deltaY) || 0.01
        const force = (k * k) / distance
        const fx = (deltaX / distance) * force
        const fy = (deltaY / distance) * force
        points[i].dx += fx
        points[i].dy += fy
        points[j].dx -= fx
        points[j].dy -= fy
      }
    }

    // 引力：有边的节点互相拉近
    for (const [a, b] of adjacency) {
      const deltaX = points[a].x - points[b].x
      const deltaY = points[a].y - points[b].y
      const distance = Math.hypot(deltaX, deltaY) || 0.01
      const force = (distance * distance) / k
      const fx = (deltaX / distance) * force
      const fy = (deltaY / distance) * force
      points[a].dx -= fx
      points[a].dy -= fy
      points[b].dx += fx
      points[b].dy += fy
    }

    // 应用位移：限制单步幅度，并夹在画布内
    for (const point of points) {
      const magnitude = Math.hypot(point.dx, point.dy)
      if (magnitude > 0) {
        const step = Math.min(magnitude, k * temperature)
        point.x += (point.dx / magnitude) * step
        point.y += (point.dy / magnitude) * step
      }
      point.x = Math.min(WIDTH - PADDING, Math.max(PADDING, point.x))
      point.y = Math.min(HEIGHT - PADDING, Math.max(PADDING, point.y))
      point.dx = 0
      point.dy = 0
    }
  }

  // 收尾：把布局紧凑地包进实际占用的矩形，避免边缘大片空白
  const xs = points.map((p) => p.x)
  const ys = points.map((p) => p.y)
  const minX = Math.min(...xs) - PADDING
  const maxX = Math.max(...xs) + PADDING
  const minY = Math.min(...ys) - PADDING
  const maxY = Math.max(...ys) + PADDING
  const width = Math.max(maxX - minX, 200)
  const height = Math.max(maxY - minY, 160)

  const placed: PlacedNode[] = points.map((point) => ({
    id: point.id,
    label: point.label,
    x: point.x - minX,
    y: point.y - minY,
  }))

  const byId = new Map(placed.map((node) => [node.id, node]))
  const placedEdges: PlacedEdge[] = []
  for (const edge of edges) {
    const from = byId.get(edge.source)
    const to = byId.get(edge.target)
    if (!from || !to) continue
    placedEdges.push({
      from: edge.source,
      to: edge.target,
      weight: edge.weight,
      flow: edge.flow ?? null,
      x1: from.x,
      y1: from.y,
      x2: to.x,
      y2: to.y,
    })
  }

  return { nodes: placed, edges: placedEdges, width, height }
}
