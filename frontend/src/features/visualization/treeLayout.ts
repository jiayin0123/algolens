import type { TreeNode } from '../../types/step'

export interface Placed {
  id: string
  value: string
  x: number
  y: number
  depth: number
}

export interface Edge {
  from: string
  to: string
  x1: number
  y1: number
  x2: number
  y2: number
}

export interface TreeLayout {
  placed: Placed[]
  edges: Edge[]
  width: number
  height: number
}

// 节点直径 48px：原先是 34px，在宽舞台上显得又小又空，数字也难读
const NODE_R = 24
// 间距跟着半径走：横向至少留出一个节点直径的余量，纵向留出两倍
const GAP_X = 68
const GAP_Y = 96

/** 一个节点的孩子。二叉树用 left/right，N 叉树用 children，两者取并集。 */
export function childrenOf(node: TreeNode): string[] {
  if (node.children && node.children.length > 0) return node.children
  return [node.left, node.right].filter((id): id is string => Boolean(id))
}

function isNary(nodes: TreeNode[]): boolean {
  return nodes.some((node) => Array.isArray(node.children) && node.children.length > 0)
}

/**
 * 树的布局。坐标在前端算（ADR-007），后端只给拓扑。
 *
 * 三种布局：
 * - `inorder`（二叉）：横坐标按中序遍历编号。BST 这样画出来天然是从左到右有序的，
 *   一眼就能看出"左小右大"。
 * - `level`：横坐标按层内位置均分。堆用这个，因为节点顺序和数组下标一一对应。
 * - `tidy`（N 叉）：叶子按出现顺序占槽位，父节点居中于第一个和最后一个孩子之间。
 */
export function layoutTree(
  nodes: TreeNode[],
  rootId: string | null,
  mode: 'inorder' | 'level',
): TreeLayout {
  if (!rootId || nodes.length === 0) {
    return { placed: [], edges: [], width: 0, height: 0 }
  }

  const byId = new Map(nodes.map((node) => [node.id, node]))
  const positioned = new Map<string, { x: number; depth: number }>()
  let maxDepth = 0

  if (mode === 'inorder' && isNary(nodes)) {
    // 叶子从左到右依次占位，父节点取第一个和最后一个孩子的中点
    let slot = 0
    const walk = (id: string, depth: number): number | null => {
      const node = byId.get(id)
      if (!node) return null
      maxDepth = Math.max(maxDepth, depth)
      const kids = childrenOf(node).filter((child) => byId.has(child))
      if (kids.length === 0) {
        const x = slot
        slot += 1
        positioned.set(id, { x, depth })
        return x
      }
      const childXs = kids.map((child) => walk(child, depth + 1)).filter((x): x is number => x !== null)
      const x = childXs.length > 0 ? (childXs[0] + childXs[childXs.length - 1]) / 2 : slot++
      positioned.set(id, { x, depth })
      return x
    }
    walk(rootId, 0)
  } else if (mode === 'inorder') {
    // 中序遍历给每个节点一个递增的序号，横坐标 = 序号
    let counter = 0
    const walk = (id: string | null, depth: number) => {
      if (!id) return
      const node = byId.get(id)
      if (!node) return
      maxDepth = Math.max(maxDepth, depth)
      walk(node.left, depth + 1)
      positioned.set(id, { x: counter, depth })
      counter += 1
      walk(node.right, depth + 1)
    }
    walk(rootId, 0)
  } else {
    // 层序：第 d 层有 2^d 个"槽位"，节点落在自己那一格的中心
    const queue: { id: string; index: number; depth: number }[] = [
      { id: rootId, index: 0, depth: 0 },
    ];
    while (queue.length > 0) {
      const current = queue.shift()!
      const node = byId.get(current.id)
      if (!node) continue
      maxDepth = Math.max(maxDepth, current.depth)
      positioned.set(current.id, { x: current.index, depth: current.depth })

      const leftSlot = 2 * current.index
      if (node.left) {
        queue.push({ id: node.left, index: leftSlot, depth: current.depth + 1 })
      }
      if (node.right) {
        queue.push({ id: node.right, index: leftSlot + 1, depth: current.depth + 1 })
      }
    }
  }

  const maxX = Math.max(...[...positioned.values()].map((p) => p.x), 0)
  const width = (maxX + 1) * GAP_X
  const height = (maxDepth + 1) * GAP_Y

  // inorder 的 x 是序号，level 的 x 是槽位下标：都乘以格宽即可
  const placed: Placed[] = []
  for (const node of nodes) {
    const pos = positioned.get(node.id)
    if (!pos) continue
    placed.push({
      id: node.id,
      value: String(node.value),
      x: GAP_X / 2 + pos.x * GAP_X,
      y: GAP_Y / 2 + pos.depth * GAP_Y,
      depth: pos.depth,
    })
  }

  const centerOf = new Map(placed.map((p) => [p.id, p]))
  const edges: Edge[] = []
  for (const node of nodes) {
    const parent = centerOf.get(node.id)
    if (!parent) continue
    for (const childId of childrenOf(node)) {
      const child = centerOf.get(childId)
      if (!child) continue
      edges.push({
        from: node.id,
        to: childId,
        x1: parent.x,
        y1: parent.y + NODE_R,
        x2: child.x,
        y2: child.y - NODE_R,
      })
    }
  }

  return { placed, edges, width, height }
}

export const TREE_NODE_R = NODE_R