import type { AlgorithmContent } from './types'

export const PRIM_CONTENT: AlgorithmContent = {
  slug: 'prim',
  title: 'Prim 算法',
  en: "Prim's Algorithm",
  categoryName: '图论',
  difficulty: 'advanced',
  inputKind: 'graph',
  summary:
    '从一个点开始长树：每次都挑"一头在树里、一头在树外"的最便宜那条边，把新节点拉进来。像滚雪球，越滚越大。',
  complexity: {
    best: 'O(E log V)',
    avg: 'O(E log V)',
    worst: 'O(V²)',
    space: 'O(V)',
    stable: null,
    curve: 'n log n',
    notes: {
      best: '用优先队列维护候选边，每次取最小是 log E',
      avg: '每条边最多被考虑几次，总共 E 次',
      worst: '朴素实现每轮扫描所有边找最小，是 O(V·E)；邻接矩阵版是 O(V²)',
      space: '要存树节点集合和候选边集合',
    },
  },
  principle: [
    {
      title: '从一个点开始',
      body: '任意选一个起点当作初始的树。之后每一步都让这棵树长大一个节点和一个边。',
    },
    {
      title: '只考虑跨界边',
      body: '对每条边看两端：都在树里就跳过，都在树外也跳过，只有一内一外的才是候选。这里挑权重最小的那条。',
    },
    {
      title: '为什么这样是对的',
      body: '这叫"割性质"：把节点分成树内和树外两部分，横跨这个割的最轻边一定属于某个最小生成树。每次选最轻的，最终就是最优解。',
    },
    {
      title: '它和 Dijkstra 长得像',
      body: '两者都是"每次取最小、然后松弛邻居"。区别在存的量：Dijkstra 存"到起点的累计距离"，Prim 存"到树的单条边权重"。',
    },
  ],
  pitfalls: [
    '候选边必须一内一外。把两端都在树外的边也算进来，会选出一堆互不相连的边。',
    '图不连通时要提前收尾——树长不满所有节点，继续找也找不到候选边。',
    '朴素实现每轮扫全部边是 O(V·E)，节点多时要用优先队列优化。',
  ],
}

export const KRUSKAL_CONTENT: AlgorithmContent = {
  slug: 'kruskal',
  title: 'Kruskal 算法',
  en: "Kruskal's Algorithm",
  categoryName: '图论',
  difficulty: 'advanced',
  inputKind: 'graph',
  summary:
    '把边按权重从小到大排队，逐条考虑：两端还没连通就收下，已经连通就跳过（加上会成环）。判断"连不连通"靠并查集。',
  complexity: {
    best: 'O(E log E)',
    avg: 'O(E log E)',
    worst: 'O(E log E)',
    space: 'O(V)',
    stable: null,
    curve: 'n log n',
    notes: {
      best: '排序本身就是 O(E log E)，这是主导项',
      avg: '排序 + 每条边一次并查集操作（近似 O(1)）',
      worst: '同上，没有更坏的情况',
      space: '并查集要存每个节点的父指针，共 V 个',
    },
  },
  principle: [
    {
      title: '先排序',
      body: '把全部边按权重从小到大排。贪心的前提就是"先看便宜的"——所有决定都按这个顺序做。',
    },
    {
      title: '能加就加，会成环就跳过',
      body: '逐条看边：如果两端在同一个连通分量里，加上它必然形成环，跳过；不在同一个分量里，收下它并合并两个分量。',
    },
    {
      title: '并查集负责判断',
      body: '每个节点记一个父指针，顺着找到根就是它所属分量的代表元。两端代表元相同说明已连通。路径压缩让这个过程接近常数时间。',
    },
    {
      title: '和 Prim 的取舍',
      body: 'Kruskal 适合稀疏图（边少），因为它的开销主要在排序。Prim 适合稠密图。两者答案相同：总权重一样。',
    },
  ],
  pitfalls: [
    '判断"会不会成环"必须用并查集，不能只看两个端点有没有被用过——那是两回事。',
    '合并时改的是"根"的父指针，不是节点自己的。',
    '选满 V-1 条边就可以停，剩下的边不用再看。',
  ],
}