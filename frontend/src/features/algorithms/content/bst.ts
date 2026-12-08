import type { AlgorithmContent } from './types'

export const BST_CONTENT: AlgorithmContent = {
  slug: 'bst',
  title: '二叉搜索树',
  en: 'Binary Search Tree',
  categoryName: '数据结构',
  difficulty: 'intermediate',
  summary:
    '每个节点都满足"左边全小、右边全大"。所以每次比较都能排除一整棵子树——这也是它和二分查找共用同一套直觉的地方。',
  complexity: {
    best: 'O(log n)',
    avg: 'O(log n)',
    worst: 'O(n)',
    space: 'O(n)',
    stable: null,
    curve: 'log n',
    notes: {
      best: '树长得比较平衡时，每层砍掉一半，深度是 log n',
      avg: '随机插入顺序下，期望深度约 1.39 log n',
      worst: '按升序插入会退化成一条链，查找变成 O(n)',
      space: '每个节点存一个值和两个引用，共 n 个节点',
    },
  },
  principle: [
    {
      title: '一条不变式',
      body: '对任意节点，它左子树里所有值都小于它，右子树里所有值都大于它。这一条决定了整棵树的所有行为。',
    },
    {
      title: '插入就是一路比较',
      body: '从根开始：比当前节点大就往右走，小就往左走，走到空位就挂上去。插入的位置完全由这条路径决定。',
    },
    {
      title: '形状取决于插入顺序',
      body: '同样一组数，先插中间的值会得到一棵平衡的树；按升序插入则一路向右，退化成一个链表。这是它最脆弱的地方。',
    },
    {
      title: '中序就是升序',
      body: '按"左 → 根 → 右"遍历，得到的序列一定从小到大。舞台上的横坐标就是按中序排的，所以从左往右看天然有序。',
    },
  ],
  pitfalls: [
    '按升序插入会退化成链表，查找退回 O(n)——实际实现要用 AVL 或红黑树来平衡。',
    '删除节点有三种情况（叶子 / 单孩子 / 双孩子），双孩子要用后继替换，是这里最容易写错的地方。',
    '这里要求值互不相同，重复值会让"往哪边走"没有明确答案。',
  ],
}