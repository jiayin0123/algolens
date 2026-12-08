import type { AlgorithmContent } from './types'

export const QUEUE_CONTENT: AlgorithmContent = {
  slug: 'queue',
  title: '队列',
  en: 'Queue',
  categoryName: '数据结构',
  difficulty: 'beginner',
  inputKind: 'josephus',
  summary:
    '先进先出。队尾进、队头出。这里用约瑟夫环来演示——数到第 k 个人之前，先把队头的人挪到队尾重新排队，数到了就淘汰出队。',
  complexity: {
    best: 'O(1)',
    avg: 'O(1)',
    worst: 'O(1)',
    space: 'O(n)',
    stable: null,
    curve: '1',
    notes: {
      best: '入队和出队都只动一端，常数时间',
      avg: '同理。注意这指的是单次操作，不是整个约瑟夫环',
      worst: '用数组实现时，出队要整体前移才是 O(n)；这里用队列语义，不关心底层搬移',
      space: '队列里最多同时存在 n 个人',
    },
  },
  principle: [
    {
      title: '两个开口，各管一头',
      body: '队尾只能进，队头只能出。这和栈的唯一区别就是开口数量——但由此产生的用途完全不同。',
    },
    {
      title: '约瑟夫环怎么转起来',
      body: '所有人先入队。每轮把队头的人取出来、再放回队尾，重复 k-1 次；第 k 个取出来就不再放回，直接淘汰。',
    },
    {
      title: '"挪到队尾"就是 rotate',
      body: '出队再入队，等于把队首转到了队尾。整个队列就像一个转盘，每次挪一格，数到谁谁出局。',
    },
    {
      title: '为什么不是 O(n) 算法',
      body: '约瑟夫环总共要做 n × k 次队列操作，每次 O(1)。队列本身是常数操作，环的复杂度来自操作次数。',
    },
  ],
  pitfalls: [
    '队的出队是从队头取，不是从队尾。用数组实现时 pop() 取的是尾部，语义正好相反。',
    '剩下的最后一个人不需要再挪，循环条件是"队列长度 > 1"。',
    'k=1 的情况要单独考虑：每轮直接淘汰队头，退化成简单报数。',
  ],
}