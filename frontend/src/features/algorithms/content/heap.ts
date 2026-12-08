import type { AlgorithmContent } from './types'

export const HEAP_CONTENT: AlgorithmContent = {
  slug: 'heap',
  title: '堆',
  en: 'Heap',
  categoryName: '数据结构',
  difficulty: 'intermediate',
  summary:
    '一棵完全二叉树，且每个节点都不小于它的孩子。它的精妙之处在于：同一份数据既是树、也是数组——下标 i 的孩子是 2i+1 和 2i+2，不需要真的存指针。',
  complexity: {
    best: 'O(1)',
    avg: 'O(log n)',
    worst: 'O(log n)',
    space: 'O(n)',
    stable: null,
    curve: 'log n',
    notes: {
      best: '取堆顶最大值是 O(1)——数组第 0 个就是',
      avg: '插入后要上浮，平均只浮几层，但仍按 log n 计',
      worst: '新元素一路浮到顶，走的正好是树的高度 log n',
      space: '完全二叉树可以直接存在数组里，不需要额外指针',
    },
  },
  principle: [
    {
      title: '完全二叉树',
      body: '除了最后一层，每层都是满的，最后一层从左往右填。这个形状约束带来了一个红利：它能用连续数组表示，不浪费空间。',
    },
    {
      title: '堆序性质',
      body: '每个节点都不小于它的两个孩子（大顶堆）。注意它只约束父子，不约束兄弟——所以堆是"局部有序"的，不是排序结果。',
    },
    {
      title: '插入就是上浮',
      body: '新元素先放到最后（数组末尾），然后不断和父节点比较：比父亲大就交换，直到不比自己父亲大为止。',
    },
    {
      title: '树和数组是同一份数据',
      body: '下标 i 的左孩子是 2i+1、右孩子是 2i+2，父节点是 (i-1)//2。舞台下方的数组视图就是这个映射的直接体现。',
    },
  ],
  pitfalls: [
    '堆只保证父子有序，数组并不是排好序的。要排序必须反复取堆顶再下沉。',
    '下标关系容易记错：左右孩子是 2i+1 / 2i+2，不是 2i / 2i+1。',
    '上浮时比较对象是"父节点"，别写成兄弟节点；兄弟之间没有顺序关系。',
  ],
}