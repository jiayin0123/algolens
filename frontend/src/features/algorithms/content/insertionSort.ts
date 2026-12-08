import type { AlgorithmContent } from './types'

export const INSERTION_CONTENT: AlgorithmContent = {
  slug: 'insertion-sort',
  title: '插入排序',
  en: 'Insertion Sort',
  categoryName: '排序',
  difficulty: 'beginner',
  summary:
    '像整理手牌：把第 i 张牌抽出来，从右往左比，比它大的牌都往右挪一格，腾出位置再插进去。左边始终是一手已经理顺的牌。',
  complexity: {
    best: 'O(n)',
    avg: 'O(n²)',
    worst: 'O(n²)',
    space: 'O(1)',
    stable: true,
    curve: 'n2',
    notes: {
      best: '已经有序时，每次只比较一次就发现不用挪，总共 n-1 次比较',
      avg: '平均要挪动已排序区间的一半，整体仍是平方级',
      worst: '完全逆序，每一轮都要把整个前缀右移一格',
      space: '原地移动，额外只暂存一个 key',
    },
  },
  principle: [
    {
      title: '左边是已排序的手牌',
      body: '从下标 1 开始，0 到 i-1 当作已经理顺的一手牌。每轮把第 i 张牌插到它该在的位置。',
    },
    {
      title: '先把 key 抽出来',
      body: 'items[i] 存进变量 key，原位置就空出来了——这一步很重要，因为后面的右移会把 items[i] 覆盖掉。',
    },
    {
      title: '比 key 大的都右移',
      body: '从 i-1 往左比：只要 items[j] > key，就把 items[j] 右移一格。这就是"写入"事件，和冒泡的交换不是一回事。',
    },
    {
      title: '把 key 放进空位',
      body: '循环停在第一个不大于 key 的位置 j，key 应该落在 j+1。注意是 j+1：比较时 j 停在了比 key 小的那个元素上。',
    },
    {
      title: '为什么它是稳定的',
      body: '只有严格大于才右移，相等元素不会互相跨过，相对顺序得以保留。冒泡稳定、选择不稳定，插入也稳定。',
    },
  ],
  pitfalls: [
    'while 条件必须是 items[j] > key，写成 >= 会把相等元素也右移，稳定性就没了。',
    '内层要用 while 而不是 for：j 必须能减到 -1 才停下（代表 key 比所有元素都小）。',
    'key 必须先存进变量，否则第一次右移就把 items[i] 覆盖了。',
    '循环结束后写的是 items[j + 1]，写成 items[j] 会覆盖掉一个不该动的元素。',
  ],
}
