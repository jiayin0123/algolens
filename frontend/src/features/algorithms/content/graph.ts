import type { AlgorithmContent } from './types'

export const BFS_CONTENT: AlgorithmContent = {
  slug: 'bfs',
  title: '广度优先搜索',
  en: 'Breadth-First Search',
  categoryName: '图论',
  difficulty: 'intermediate',
  inputKind: 'graph',
  summary:
    '从起点出发，先把所有一步能到的点全部访问完，再访问两步能到的。用队列保证"先发现的先处理"，所以它是按层扩散的。',
  complexity: {
    best: 'O(V + E)',
    avg: 'O(V + E)',
    worst: 'O(V + E)',
    space: 'O(V)',
    stable: null,
    curve: 'n',
    notes: {
      best: '每个节点入队一次、每条边检查一次，与图的形状无关',
      avg: '同上——BFS 的复杂度没有最好最坏之分',
      worst: '稀疏图和稠密图都是 O(V+E)，这是它比 Dijkstra 省事的地方',
      space: '队列里最多同时存一层节点，最坏情况下是全部顶点',
    },
  },
  principle: [
    {
      title: '队列决定顺序',
      body: '起点入队。每次取出队首处理，把它所有没访问过的邻居入队。因为队列先进先出，第一层的节点一定排在第二层前面。',
    },
    {
      title: '距离就是层数',
      body: '起点距离 0，它的邻居距离 1，再往外是 2。第一次到达某个节点时走的边数，就是它的最短边数——这是 BFS 最重要的性质。',
    },
    {
      title: '为什么必须标记已访问',
      body: '图里可能有环。如果不标记，节点会被反复入队，队列永远清不空。入队时就标记（而不是出队时），才能保证每个节点只进一次。',
    },
    {
      title: '适用场景',
      body: '无权图的最短路径、社交网络的几度好友、迷宫的最少步数。只要"每一步代价相同"，就该用 BFS。',
    },
  ],
  pitfalls: [
    '标记已访问的时机：要在入队时标记。出队时才标记会让同一个节点被重复入队多次。',
    '有环的图不标记已访问，队列会无限增长。',
    'BFS 只适用于无权图（或每步代价相同）。带权图要用 Dijkstra。',
  ],
}

export const DFS_CONTENT: AlgorithmContent = {
  slug: 'dfs',
  title: '深度优先搜索',
  en: 'Depth-First Search',
  categoryName: '图论',
  difficulty: 'intermediate',
  inputKind: 'graph',
  summary:
    '从起点出发，挑一个邻居就一直往下走，走到没路可走了再回退。用栈实现时，后压进去的先出来——所以是"一条路走到黑"。',
  complexity: {
    best: 'O(V + E)',
    avg: 'O(V + E)',
    worst: 'O(V + E)',
    space: 'O(V)',
    stable: null,
    curve: 'n',
    notes: {
      best: '每个节点访问一次、每条边检查一次',
      avg: '和 BFS 一样的复杂度，区别在访问顺序',
      worst: '递归实现时，最坏情况（一条链）会占用 V 层调用栈',
      space: '栈里最多存一条路径上的节点',
    },
  },
  principle: [
    {
      title: '栈决定顺序',
      body: '起点压栈。每次弹出一个节点，把它没访问过的邻居压栈。后进先出，所以最近压入的那个会先被处理——这就是"往深处走"。',
    },
    {
      title: '一条路走到黑',
      body: '从 A 到 B 到 D 到 E，直到 E 没有未访问的邻居，才会回退去处理 A 的另一个邻居 C。这个"回退"就是栈的弹出。',
    },
    {
      title: '递归和栈是一回事',
      body: '递归写法里，"调用栈"就是这里的栈：每进入一层就压栈，返回就弹栈。所以递归 DFS 和迭代 DFS 本质相同。',
    },
    {
      title: '适用场景',
      body: '拓扑排序、连通分量、环检测、迷宫的所有路径。只要需要"深入"而不是"扩散"，就用 DFS。',
    },
  ],
  pitfalls: [
    '栈实现时要判断"弹出时是否已访问"，因为同一个节点可能被多次压栈。',
    '递归实现在很深的图上会爆栈，要用迭代版。',
    'DFS 找到的路径不是最短路径——它只保证"能到"。要找最短还得用 BFS。',
  ],
}

export const DIJKSTRA_CONTENT: AlgorithmContent = {
  slug: 'dijkstra',
  title: 'Dijkstra 算法',
  en: "Dijkstra's Algorithm",
  categoryName: '图论',
  difficulty: 'advanced',
  inputKind: 'graph',
  summary:
    '带权图的最短路径。每次从待处理集合里挑出"当前距离最小"的节点，确定它的距离，再用它去更新邻居。贪心的正确性来自一句话：没有更短的路径了。',
  complexity: {
    best: 'O((V + E) log V)',
    avg: 'O((V + E) log V)',
    worst: 'O((V + E) log V)',
    space: 'O(V)',
    stable: null,
    curve: 'n log n',
    notes: {
      best: '用优先队列（二叉堆）实现，每次取最小是 log V',
      avg: '每条边最多触发一次入队，总共 E 次',
      worst: '朴素实现是 O(V²)，堆优化后降到 O((V+E) log V)',
      space: '要存距离表、前驱表和优先队列',
    },
  },
  principle: [
    {
      title: '贪心 + 松弛',
      body: '距离表初始：起点 0，其余无穷大。每次取出距离最小的未确定节点 u，对它的每条边 (u,v) 尝试"经由 u 到 v"是否更短，更短就更新。',
    },
    {
      title: '为什么贪心是对的',
      body: '挑出的 u 已经有当前最小距离。如果还有更短的路径，那条路必然经过某个距离比 u 还小的节点——但它已经先被确定过了。所以 u 的距离就是最终答案。',
    },
    {
      title: '和 BFS 的关系',
      body: 'BFS 是"每条边权重都是 1"的 Dijkstra。BFS 用普通队列，Dijkstra 用优先队列——区别只在"下一个处理谁"。',
    },
    {
      title: '为什么不能有负权',
      body: '贪心的前提是"距离一旦确定就不会再变小"。负权边会打破这个前提：绕一条更长的路反而更短。有负权要用 Bellman-Ford。',
    },
  ],
  pitfalls: [
    '不能处理负权边——这是算法的前提，不是实现缺陷。',
    '已经确定（已出队）的节点不能再被更新，否则贪心的前提就破了。',
    '朴素实现每次线性扫描找最小值是 O(V²)，节点多时要用堆优化。',
  ],
}