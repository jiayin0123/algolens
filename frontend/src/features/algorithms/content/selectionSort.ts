import type { AlgorithmContent } from './types'

export const SELECTION_CONTENT: AlgorithmContent = {
  slug: 'selection-sort',
  title: '选择排序',
  en: 'Selection Sort',
  categoryName: '排序',
  difficulty: 'beginner',
  summary:
    '每一轮在未排序区间里扫一遍，找出最小值，把它换到区间最前面。已排序的部分从左一点点长出来——整轮只交换一次，这是它和冒泡最实在的差别。',
  complexity: {
    best: 'O(n²)',
    avg: 'O(n²)',
    worst: 'O(n²)',
    space: 'O(1)',
    stable: false,
    curve: 'n2',
    notes: {
      best: '即使已经有序，也要扫完整个未排序区间，没有任何提前结束的机会',
      avg: '比较次数恒为 n(n-1)/2，和数据长什么样无关',
      worst: '逆序时比较次数不变，但每一轮都要真的交换',
      space: '原地交换，额外只用了一个 min_idx 变量',
    },
  },
  principle: [
    {
      title: '维护一个已排序前缀',
      body: '下标 0 到 i-1 是排好的部分。每轮结束 i 加一，前缀长一个元素，未排序区间缩小一格。',
    },
    {
      title: '扫一遍找最小值',
      body: '内层从 i+1 扫到 n-1，用 min_idx 记住当前最小值的下标。记下标而不是值——最后要靠它去交换。',
    },
    {
      title: '整轮只交换一次',
      body: '把最小值换到位置 i。比较次数和冒泡一样是 n(n-1)/2，但交换次数从 O(n²) 降到 O(n)，这是它的实际优势。',
    },
    {
      title: '为什么它不稳定',
      body: '交换会把一个元素跨过一长段距离，可能越过与它相等的元素，从而改变相对顺序。冒泡只交换相邻元素，所以稳定。',
    },
  ],
  pitfalls: [
    '内层必须从 i + 1 开始，写成 i 会让自己和自己比一次，白跑一轮。',
    '必须记下标而不是值，否则最后不知道跟谁交换。',
    'min_idx == i 时不要交换——既浪费，也会破坏稳定性。',
  ],
}
