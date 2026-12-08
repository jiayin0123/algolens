import type { AlgorithmContent } from './types'

export const MERGE_CONTENT: AlgorithmContent = {
  slug: 'merge-sort',
  title: '归并排序',
  en: 'Merge Sort',
  categoryName: '排序',
  difficulty: 'intermediate',
  summary:
    '把数组一分为二，左右各自递归排好，再把两个有序段合并成一个。合并需要一块额外的暂存区——这是它相对快排唯一明显吃亏的地方。',
  complexity: {
    best: 'O(n log n)',
    avg: 'O(n log n)',
    worst: 'O(n log n)',
    space: 'O(n)',
    stable: true,
    curve: 'n log n',
    notes: {
      best: '无论数据长什么样，划分与合并的次数都一样，没有"运气好"的情况',
      avg: '每一层合并的总代价是 n，一共 log n 层',
      worst: '仍然是 n log n —— 这是它相对快排最大的优势',
      space: '需要一块和原数组等长的辅助数组，这是它的代价',
    },
  },
  principle: [
    {
      title: '从中间切开',
      body: '取 mid = (lo + hi) // 2，左右两段各自递归。切到只剩一个元素时天然有序，递归自然收敛。',
    },
    {
      title: '复制到暂存区',
      body: '合并前先把 a[lo..hi] 整段复制进 buffer。舞台下方那一行就是它，颜色浅、字号小，因为它只是搬运的中转站。',
    },
    {
      title: '比较两个队首',
      body: 'i 指向左段队首、j 指向右段队首，谁小取谁，取走的那一侧指针后移。比较发生在辅助数组里，所以高亮的是 aux 那一行。',
    },
    {
      title: '写回原数组',
      body: '每取一个元素就写回 a[k]，k 依次后移。一段取空后，另一段剩下的元素直接依次写回即可。',
    },
    {
      title: '为什么它稳定',
      body: '相等时用 <= 优先取左段，左段的元素永远排在右段同值元素之前，相对顺序不会被破坏。',
    },
  ],
  pitfalls: [
    '辅助数组必须和原数组等长，并且要按 k 的下标对齐写回，不能从 0 开始另起一套索引。',
    '某一段取空之后，另一段剩下的元素要直接搬过去，不能再做比较。',
    '比较要用 <= 取左段（不是 <），否则相等元素会被右段抢先，稳定性就丢了。',
    '空间是 O(n) 而不是 O(log n)：辅助数组是实打实的一块内存。',
  ],
}
