import type { AlgorithmContent } from './types'

export const BINARY_CONTENT: AlgorithmContent = {
  slug: 'binary-search',
  title: '二分查找',
  en: 'Binary Search',
  categoryName: '查找',
  difficulty: 'beginner',
  inputKind: 'search',
  summary:
    '每次都看区间的中点：比目标小就把左半边整段砍掉，比目标大就砍右半边。有序性让搜索范围指数级收缩——但它只在数组已经排好序时成立。',
  complexity: {
    best: 'O(1)',
    avg: 'O(log n)',
    worst: 'O(log n)',
    space: 'O(1)',
    stable: null,
    curve: 'log n',
    notes: {
      best: '第一次取的中点正好是目标，直接命中',
      avg: '每轮区间减半，大约 log₂n 次比较',
      worst: '区间缩到空，比较次数仍然是 log₂n 量级',
      space: '只需要 lo、hi、mid 三个变量，不改动数组',
    },
  },
  principle: [
    {
      title: '前提是数组有序',
      body: '二分之所以能"看一个元素排除一半"，全靠升序这个性质。输入无序时它在逻辑上就是错的——前端会自动把数组按升序整理。',
    },
    {
      title: '取中点',
      body: 'mid = (lo + hi) // 2，只看区间正中间的那个元素。舞台上的区间底纹就是当前的 [lo, hi]。',
    },
    {
      title: '一次比较排除一半',
      body: '如果 a[mid] < 目标，那么 mid 以及它左边所有元素都不可能等于目标，lo 直接跳到 mid + 1；反之 hi 跳到 mid - 1。',
    },
    {
      title: '区间缩到空就结束',
      body: '当 lo > hi 时区间里已经没有元素可看，说明目标不在数组里。这是"没找到"的唯一判据。',
    },
    {
      title: '为什么是 log 而不是 n',
      body: '每轮长度减半，n 个元素最多缩 log₂n 次就到底。100 万个元素也只需要 20 次比较。',
    },
  ],
  pitfalls: [
    '输入必须有序——这是算法的前提，不是实现细节。',
    'lo / hi 的更新必须写成 mid + 1 / mid - 1；写成 mid 会让区间不再缩小，直接死循环。',
    'while 条件是 lo <= hi，写成 lo < hi 会漏掉区间只剩一个元素的情况。',
    'O(log n) 不含排序成本：如果数据本来无序，先排序是 O(n log n)，比线性查找还慢。',
  ],
}
