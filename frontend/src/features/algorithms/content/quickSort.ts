import type { AlgorithmContent } from './types'

export const QUICK_CONTENT: AlgorithmContent = {
  slug: 'quick-sort',
  title: '快速排序',
  en: 'Quick Sort',
  categoryName: '排序',
  difficulty: 'intermediate',
  inputKind: 'array',
  insight: {
    title: '试试最坏情况',
    body: '快速排序这里的基准固定取区间最后一个元素。如果输入已经是有序的，每次基准都是最大值，只能切掉一个元素——退化成 O(n²)。点下面的按钮换成「已有序」，再和默认输入比一下步数。',
    preset: 'sorted',
    cta: '换成已有序数组',
  },
  summary:
    '选一个基准，扫一遍把不大于它的放左边、大于它的放右边，基准就落在最终位置；然后对左右两段递归做同样的事。',
  complexity: {
    best: 'O(n log n)',
    avg: 'O(n log n)',
    worst: 'O(n²)',
    space: 'O(log n)',
    stable: false,
    curve: 'n log n',
    notes: {
      best: '每次基准都落在中间，递归深度只有 log n 层',
      avg: '随机输入下划分通常比较均匀，是实践中最快的通用排序',
      worst: '已经有序 + 取末尾作基准：每次只切掉一个元素，退化成平方级',
      space: '额外开销全在递归栈上，平均 log n 层',
    },
  },
  principle: [
    {
      title: '选基准',
      body: '这里固定取区间最后一个元素 a[hi] 作基准。舞台上它会一直是紫色。',
    },
    {
      title: '分区扫描',
      body: 'j 从左往右走，遇到不大于基准的元素就把它换到 i 的位置，i 是"已确认小于基准"区域的右边界。',
    },
    {
      title: '基准归位',
      body: '扫描结束后把基准换到 i+1。此时它左边全 ≤ 它、右边全 > 它，它的位置以后不会再变。',
    },
    {
      title: '递归两段',
      body: '对 [lo, p-1] 和 [p+1, hi] 分别递归。舞台上的紫色底纹就是当前正在处理的区间，它会随递归一层层缩小。',
    },
    {
      title: '为什么最坏是平方级',
      body: '如果每次选到的基准都是最大值（例如输入已有序、而又固定取末尾），每层只能排除一个元素，递归 n 层、每层扫 n 个。',
    },
  ],
  pitfalls: [
    'i 从 lo - 1 开始，不是 lo——它表示"小于区最后一个位置"，初始时这个区是空的。',
    '基准归位后要跳过它：递归 (lo, p-1) 和 (p+1, hi)，写成 (lo, p) 会无限递归。',
    'i 可能等于 j（自交换），基准也可能本来就在原位；这两处空交换要去掉，否则会记出"什么也没换"的步骤。',
    '固定取末尾作基准，在已排好序的输入上正好是最坏情况。',
  ],
}
