import type { AlgorithmContent } from './types'

export const LINKED_LIST_CONTENT: AlgorithmContent = {
  slug: 'linked-list',
  title: '链表',
  en: 'Linked List',
  categoryName: '数据结构',
  difficulty: 'beginner',
  summary:
    '节点靠 next 一根根串起来，没有下标、不能随机访问。这里用反转链表来演示——指针 prev / cur / next 同时在动，方向被整个掰回来。',
  complexity: {
    best: 'O(1)',
    avg: 'O(n)',
    worst: 'O(n)',
    space: 'O(1)',
    stable: null,
    curve: 'n',
    notes: {
      best: '在已知位置插入或删除是常数时间——这正是链表相对数组的优势',
      avg: '访问第 k 个节点必须从头走 k 步，平均要遍历一半',
      worst: '要找的元素在最后，必须走完整条链',
      space: '反转链表只需要三个指针，不额外开空间',
    },
  },
  principle: [
    {
      title: '节点 + 指针',
      body: '每个节点存一个值和一根指向下一个节点的引用。链表本身只知道 head 在哪，其余全靠顺藤摸瓜。',
    },
    {
      title: '为什么反转要用三个指针',
      body: '改写 cur.next 之后就再也找不到原来的下一个节点了。所以必须先用 next 把它存下来，再改指针，最后让 cur 前进。',
    },
    {
      title: 'prev 的作用',
      body: 'prev 是"已经反转好的那一段"的头部。每一步把 cur 的 next 掰向 prev，再把 prev 挪到 cur，反转好的那段就长了一节。',
    },
    {
      title: '为什么最后要改 head',
      body: '反转完成后，原来的尾节点变成了头。而 head 还指着原来的头（现在成了尾），必须改成 prev。',
    },
  ],
  pitfalls: [
    '不先存 next 就改 cur.next，会直接丢掉后半条链，循环走不下去。',
    '循环结束时 cur 是 None，prev 才是新的头。返回 cur 会得到空链表。',
    'head 必须显式改成 prev，否则整条链虽然反了，入口还是错的。',
  ],
}