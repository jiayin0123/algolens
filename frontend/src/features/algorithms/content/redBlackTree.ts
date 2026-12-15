import type { AlgorithmContent } from './types'

export const RED_BLACK_TREE_CONTENT: AlgorithmContent = {
  slug: 'red-black-tree',
  title: '红黑树',
  en: 'Red-Black Tree',
  categoryName: '数据结构',
  difficulty: 'advanced',
  inputKind: 'tree-target',
  summary:
    '二叉搜索树的加强版：每个节点多一个颜色，用五条性质把树高压在 O(log n)。插入和删除都可能破坏性质，靠变色和旋转修回来。',
  complexity: {
    best: 'O(log n)',
    avg: 'O(log n)',
    worst: 'O(log n)',
    space: 'O(n)',
    stable: null,
    curve: 'log n',
    notes: {
      best: '沿一条根到叶子的路径走，旋转次数是常数',
      avg: '插入、删除、查找都是对数级',
      worst: '红黑性质保证树高不超过 2 log₂(n+1)，不会退化成链表',
      space: '每个节点存值、颜色和左右、父三个指针',
    },
  },
  principle: [
    {
      title: '五条性质',
      body: '每个节点是红或黑；根是黑；叶子（NIL）是黑；红节点的孩子都是黑；从任一节点到叶子的每条路径黑节点数相同。前四条保证"不红红"，第五条保证"黑高一致"。',
    },
    {
      title: '插入先当红节点',
      body: '新节点染成红色，不会改变任何路径的黑节点数，只可能和父节点形成"红红"。所以修复只需要处理父节点也是红色的情况。',
    },
    {
      title: '变色还是旋转',
      body: '看叔叔节点：叔叔是红色，就把父叔染黑、祖父染红，问题上移；叔叔是黑色，就做一次或两次旋转，再重新染色。',
    },
    {
      title: '删除更难',
      body: '删除黑色节点会让某条路径少一个黑节点。修复时看兄弟节点的颜色和它两个孩子的颜色，分成四种情况，用变色和旋转把黑高补回来。',
    },
    {
      title: '为什么能平衡',
      body: '每条路径黑节点数相同，红节点又不能相邻，所以最长路径最多是最短路径的两倍，树高就是 O(log n)。',
    },
  ],
  pitfalls: [
    '新插入的节点默认是红色，不要一开始就染黑——那会直接破坏黑高。',
    '删除修复的四种情况不要死背，先看兄弟是红还是黑、兄弟的两个孩子是什么颜色。',
    '这里用 NIL 哨兵节点表示空叶子；界面上不画 NIL，只画真实节点。',
    '输入值必须互不相同；删除目标不在树里时，会走「没找到」分支并直接结束。',
  ],
}
