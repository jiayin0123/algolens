import type { AlgorithmContent } from './types'

/** 第二批算法：堆排序、希尔排序、计数排序、线性查找、拓扑排序、Bellman-Ford */

export const HEAP_SORT_CONTENT: AlgorithmContent = {
  slug: 'heap-sort',
  title: '堆排序',
  en: 'Heap Sort',
  categoryName: '排序',
  difficulty: 'intermediate',
  summary:
    '先把数组整理成大顶堆（每个父节点都不小于孩子），然后反复把堆顶换到末尾、再把剩下的部分重新调成堆。它和归并、快排最大的区别是：完全原地，而且不用递归。',
  complexity: {
    best: 'O(n log n)',
    avg: 'O(n log n)',
    worst: 'O(n log n)',
    space: 'O(1)',
    stable: false,
    curve: 'n log n',
    notes: {
      best: '任何输入都要走完建堆和 n 次调整，没有"提前结束"的机会',
      avg: '建堆 O(n)，之后 n 次下沉各 O(log n)',
      worst: '最坏也是 O(n log n)——这是它相对快排的优势',
      space: '完全原地交换，不需要辅助数组',
    },
  },
  insight: {
    title: '试试已经有序的数组',
    body: '很多人以为"已经有序"对所有排序都是好消息。堆排序不吃这一套：它照样要走完建堆和 n 次下沉。点下面的按钮换成有序数组，看看步数几乎没有变化——这正是它"最坏也是 O(n log n)"的原因。',
    preset: 'sorted',
    cta: '换成已有序数组',
  },
  principle: [
    {
      title: '堆是一棵用数组表示的完全二叉树',
      body: '下标 i 的左孩子是 2i+1，右孩子是 2i+2，父节点是 (i-1)/2。不需要真的建树，靠下标算就行——这就是为什么堆排序能做到 O(1) 额外空间。',
    },
    {
      title: '建堆从最后一个非叶子节点往前扫',
      body: '从 n/2-1 开始往回，对每个节点做一次"下沉"。叶子节点本来就没有孩子，不用管。这个建堆过程的总代价其实是 O(n)，比逐次插入的 O(n log n) 更省。',
    },
    {
      title: '排序阶段：换走堆顶，再修堆',
      body: '堆顶一定是当前最大值，把它和末尾交换，末尾就位了。然后把参与排序的范围缩小一个，对新堆顶做一次下沉。重复到只剩一个元素。',
    },
  ],
  pitfalls: [
    '下标算错是最常见的 bug：左孩子是 2i+1 而不是 2i。',
    '堆排序不稳定。相同值的元素在反复交换中会改变相对顺序。',
    '虽然最坏也是 O(n log n)，但实际常数比快排大，而且访问模式对缓存不友好。',
  ],
}

export const SHELL_SORT_CONTENT: AlgorithmContent = {
  slug: 'shell-sort',
  title: '希尔排序',
  en: 'Shell Sort',
  categoryName: '排序',
  difficulty: 'intermediate',
  summary:
    '插入排序一次只能把元素往前挪一格，遇到逆序数组效率很差。希尔排序先用大间隔做粗排，让元素一次跳很远；间隔逐步缩小到 1 时，数组已经"大致有序"，最后一轮插入排序会非常快。',
  complexity: {
    best: 'O(n log n)',
    avg: '取决于间隔序列',
    worst: 'O(n²)',
    space: 'O(1)',
    stable: false,
    curve: 'n log n',
    notes: {
      best: '数组已基本有序时，每一轮几乎没有交换',
      avg: '用 n/2 折半序列大约是 O(n^1.3)，比插入排序好得多',
      worst: '折半序列的最坏情况仍是 O(n²)',
      space: '原地分组，不需要额外数组',
    },
  },
  insight: {
    title: '试试完全逆序',
    body: '希尔排序的价值在逆序输入上最明显。点下面的按钮换成完全逆序，和插入排序对比步数：同样 8 个元素，希尔排序往前的"大跳"能省掉大量逐格挪动。',
    preset: 'reverse',
    cta: '换成完全逆序',
  },
  principle: [
    {
      title: '间隔序列决定性能',
      body: '最简单的做法是 gap 从 n/2 开始每次折半。也有更优的序列（比如 Knuth 的 1,4,13,40…），能把最坏情况压到 O(n^1.5)。本项目用的是折半序列，因为它最好讲。',
    },
    {
      title: '每一轮是"分组插入排序"',
      body: '间隔为 gap 时，所有下标相差 gap 的元素属于同一组，组内做插入排序。因为组之间互不影响，看起来就像在原地跳着排。',
    },
    {
      title: '最后一轮 gap=1 就是普通插入排序',
      body: '但此时数组已经"大致有序"，插入排序在近似有序的输入上是接近 O(n) 的——前面几轮的粗排没有白费。',
    },
  ],
  pitfalls: [
    '希尔排序不稳定：相同元素可能被分到不同组，相对顺序会变。',
    '间隔序列影响巨大，但课本题默认用折半，面试时要说明"取决于序列"。',
    '最后一轮必须保证 gap=1，否则数组不会真正有序。',
  ],
}

export const COUNTING_SORT_CONTENT: AlgorithmContent = {
  slug: 'counting-sort',
  title: '计数排序',
  en: 'Counting Sort',
  categoryName: '排序',
  difficulty: 'intermediate',
  summary:
    '它根本不比较元素，而是数每个值出现了几次，用计数数组直接算出每个元素该放哪。代价是需要 O(最大值) 的额外空间，所以只适合整数范围不大的场景。',
  complexity: {
    best: 'O(n + k)',
    avg: 'O(n + k)',
    worst: 'O(n + k)',
    space: 'O(k)',
    stable: true,
    curve: 'n',
    notes: {
      best: 'k 是最大值。所有情况下都要扫一遍数组加一遍计数',
      avg: '没有"坏输入"——这是它比比较排序强的地方',
      worst: '同样是 O(n+k)，不会退化',
      space: '需要一个长度 k+1 的计数数组',
    },
  },
  insight: {
    title: '看看它的上限在哪',
    body: '计数排序是 O(n+k)，k 是最大值。如果数据里有 9 但也有 999999，就得开一个百万长度的数组——空间直接爆掉。这就是"线性时间"的代价：它只在值域小的时候成立。',
    preset: 'equal',
    cta: '换成全部相等',
  },
  principle: [
    {
      title: '第一步：数频率',
      body: '扫一遍原数组，counts[v] 记录值 v 出现了几次。这一步是 O(n)。',
    },
    {
      title: '第二步：前缀和',
      body: '把 counts 变成前缀和之后，counts[v] 表示"不大于 v 的元素有几个"。这个数字减去自己出现的次数，就是它应该放的位置区间。',
    },
    {
      title: '第三步：从后往前放，保证稳定',
      body: '倒序扫描原数组，每个元素放到 counts[v]-1 的位置，然后把 counts[v] 减一。倒序是为了让相同值的元素保持原来的先后顺序。',
    },
  ],
  pitfalls: [
    '只适用于非负整数（或能映射到小范围整数的数据）。浮点数和字符串用不了。',
    '最大值很大时空间会爆炸，这是它最大的限制。',
    '倒序放回是稳定性的关键，正序会破坏稳定性。',
  ],
}

export const LINEAR_SEARCH_CONTENT: AlgorithmContent = {
  slug: 'linear-search',
  title: '线性查找',
  en: 'Linear Search',
  categoryName: '查找',
  difficulty: 'beginner',
  inputKind: 'search',
  summary:
    '从第一个元素开始逐个比较，找到就停，扫完没有就报告未找到。它慢，但它是唯一不需要任何前提的查找方式——数据可以无序、可以随时插入。',
  complexity: {
    best: 'O(1)',
    avg: 'O(n)',
    worst: 'O(n)',
    space: 'O(1)',
    stable: null,
    curve: 'n',
    notes: {
      best: '第一个元素就是目标',
      avg: '平均要扫一半',
      worst: '目标在最后一个，或者压根不存在',
      space: '只要一个下标变量',
    },
  },
  insight: {
    title: '为什么还要用它',
    body: '二分查找是 O(log n)，但前提是数组有序。如果数据本来无序、而且只查一次，排序的 O(n log n) 反而比线性扫描的 O(n) 更贵。把目标改成一个不存在的值，看它老老实实扫完全程——这个"最坏情况"正是二分的价值所在。',
    preset: 'sorted',
    cta: '换成已有序数组',
  },
  principle: [
    {
      title: '唯一没有前提的查找',
      body: '不要求有序、不要求能随机访问（链表也能用）。这是它慢却不可替代的原因。',
    },
    {
      title: '和二分的分工',
      body: '数据无序且只查一次 → 线性。数据有序或要查很多次 → 二分。排序的成本能不能摊薄，取决于查询次数。',
    },
  ],
  pitfalls: [
    '找到后必须立刻返回，否则会做无谓的比较。',
    '在链表上做线性查找是 O(n)，但常数比数组大得多（没有缓存友好性）。',
  ],
}

export const TOPOLOGICAL_SORT_CONTENT: AlgorithmContent = {
  slug: 'topological-sort',
  title: '拓扑排序',
  en: 'Topological Sort',
  categoryName: '图论',
  difficulty: 'intermediate',
  inputKind: 'graph',
  summary:
    '在有向无环图里，把节点排成一个顺序，让每条边都从前面指向后面。Kahn 算法的做法很朴素：反复找出入度为 0 的节点，取走它，并让它指向的节点入度减一。',
  complexity: {
    best: 'O(V + E)',
    avg: 'O(V + E)',
    worst: 'O(V + E)',
    space: 'O(V)',
    stable: null,
    curve: 'n',
    notes: {
      best: '每个节点和每条边都只处理一次',
      avg: '同样的线性代价',
      worst: '即便有环，也只是提前结束，复杂度不变',
      space: '需要入度表和队列',
    },
  },
  insight: {
    title: '如果图里有环会怎样',
    body: '把输入的边改成 A-B,B-C,C-A（一个三角形），再跑一次。你会发现输出序列永远凑不齐——环上的节点入度永远降不到 0。这就是"拓扑排序只存在于有向无环图"的实际含义。',
    preset: 'sorted',
    cta: '换成有序预设',
  },
  principle: [
    {
      title: '入度是关键',
      body: '入度是"有多少条边指向我"。入度为 0 说明没有任何前置依赖，可以立刻执行。取走一个节点后，它指向的节点就少了一个依赖。',
    },
    {
      title: '为什么能检测环',
      body: '如果最后输出的节点数少于总数，剩下的节点一定互相指向、谁也不肯先走——正好构成一个环。',
    },
    {
      title: '实际用途',
      body: '课程先修关系、构建系统的依赖顺序、任务调度，本质都是拓扑排序。',
    },
  ],
  pitfalls: [
    '拓扑序通常不唯一。队列里同时有多个入度 0 的节点时，取哪个都合法。',
    '只适用于有向图。无向图里"谁先谁后"没有意义。',
    'DFS 也能做拓扑排序（后序取反），但要额外做环检测。',
  ],
}

export const BELLMAN_FORD_CONTENT: AlgorithmContent = {
  slug: 'bellman-ford',
  title: 'Bellman-Ford 算法',
  en: 'Bellman-Ford',
  categoryName: '图论',
  difficulty: 'advanced',
  inputKind: 'graph',
  summary:
    'Dijkstra 的贪心前提是"边权非负"，一旦出现负权边就会给出错误答案。Bellman-Ford 放弃贪心，改成把所有边反复松弛 V-1 轮——代价是 O(VE)，换来对负权边的支持。',
  complexity: {
    best: 'O(E)',
    avg: 'O(VE)',
    worst: 'O(VE)',
    space: 'O(V)',
    stable: null,
    curve: 'n2',
    notes: {
      best: '如果第一轮就没有任何更新，可以提前结束',
      avg: '一般要跑好几轮才会收敛',
      worst: '固定 V-1 轮，每轮扫全部边',
      space: '只要一个距离表和一个前驱表',
    },
  },
  insight: {
    title: '负权边让 Dijkstra 失效',
    body: '试试这组边：A-B:4, A-C:5, C-B:-3。Dijkstra 会先确定 B 的距离是 4，然后再也不回头看；但正确答案是 A→C→B = 2。Bellman-Ford 通过反复松弛能纠正过来——因为它在每一轮都会重新检查所有边。',
    preset: 'sorted',
    cta: '换成有序预设',
  },
  principle: [
    {
      title: '为什么是 V-1 轮',
      body: '一条最短路径最多包含 V-1 条边（不含环）。每一轮至少能确定"再多走一条边"的最短距离，所以 V-1 轮之后所有最短路都能找到。',
    },
    {
      title: '松弛是什么意思',
      body: '如果 dist[u] + w(u,v) < dist[v]，就把 dist[v] 更新掉。本质是"从 u 绕过去会不会更近"。',
    },
    {
      title: '还能检测负环',
      body: '如果第 V 轮仍然有边能被松弛，说明存在负权环——绕着它转圈可以无限减小距离，最短路径根本不存在。',
    },
  ],
  pitfalls: [
    'O(VE) 比 Dijkstra 的 O(E log V) 慢不少，能不用就不用。',
    '无向图里出现负权边基本等于有负环（来回走一趟就是环）。',
    '注意"不可达"和"距离为 0"是两回事，要用 None 而不是 0 表示不可达。',
  ],
}