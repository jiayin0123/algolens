import type { AlgorithmContent } from './types'

export const BUBBLE_CONTENT: AlgorithmContent = {
  slug: 'bubble-sort',
  title: '冒泡排序',
  en: 'Bubble Sort',
  categoryName: '排序',
  difficulty: 'beginner',
  summary:
    '反复比较相邻的两个元素，如果顺序不对就交换。每跑完一轮，当前区间里最大的元素就"冒"到了末尾——所以下一轮可以少看一个。',
  complexity: {
    best: 'O(n)',
    avg: 'O(n²)',
    worst: 'O(n²)',
    space: 'O(1)',
    stable: true,
    curve: 'n2',
    notes: {
      best: '数组已经有序，一轮扫描没有交换，直接提前结束',
      avg: '随机顺序下，大约一半的相邻对需要交换',
      worst: '完全逆序，每一对都要交换，而且要跑满 n-1 轮',
      space: '只在原数组上交换，不需要额外空间',
    },
  },
  principle: [
    {
      title: '比较相邻元素',
      body: '从下标 0 开始，比较 a[j] 和 a[j+1]。这一对相邻元素的比较，是冒泡排序唯一的基本动作。',
    },
    {
      title: '逆序就交换',
      body: '如果 a[j] > a[j+1]，说明顺序反了，交换两者。一轮下来，区间里最大的元素会被一路换到最右端，它的位置就永久确定了。',
    },
    {
      title: '区间逐轮收缩',
      body: '第 i 轮结束后，末尾 i+1 个元素已经有序，下一轮只需扫描前 n-1-i 个。这是复杂度里那个 n² 的来源。',
    },
    {
      title: '提前结束',
      body: '如果某一轮一次交换都没有发生，说明整个数组已经有序，可以直接跳出。这是最好情况 O(n) 的来源。',
    },
  ],
  pitfalls: [
    '内层循环的上界是 n - 1 - i，写成 n - 1 会重复扫描已排好的部分。',
    'swapped 标志必须每轮开始时重置，否则提前退出永远不会触发。',
    '交换时先取临时值，否则两个变量会被覆盖成同一个值——Python 的元组赋值恰好避开了这个坑。',
  ],
}
