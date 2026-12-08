import type { AlgorithmContent } from './types'

export const STACK_CONTENT: AlgorithmContent = {
  slug: 'stack',
  title: '栈',
  en: 'Stack',
  categoryName: '数据结构',
  difficulty: 'beginner',
  inputKind: 'brackets',
  summary:
    '后进先出。只在一端压入和弹出，最新放进去的总是第一个出来。这里用括号匹配来演示——每遇到一个右括号，它必须和栈顶那个左括号是同一种类型。',
  complexity: {
    best: 'O(1)',
    avg: 'O(1)',
    worst: 'O(1)',
    space: 'O(n)',
    stable: null,
    curve: '1',
    notes: {
      best: 'push / pop 都只动栈顶一个位置，与栈里有多少元素无关',
      avg: '同理，平均也是常数时间',
      worst: '不存在退化情况——这正是栈的价值',
      space: '最坏情况下（全是左括号）整个串都要进栈',
    },
  },
  principle: [
    {
      title: '只有一个开口',
      body: '栈就像一摞盘子：你只能从最上面拿走，也只能放到最上面。这个"只有一端可操作"的限制，正是它全部能力的来源。',
    },
    {
      title: '括号匹配怎么用上它',
      body: '从左往右扫描。遇到左括号就压栈；遇到右括号，就去和栈顶比——栈顶永远是最内层、最近的那个左括号，天然符合"最近未闭合的最先闭合"这个规则。',
    },
    {
      title: '三种失败方式',
      body: '右括号来了但栈是空的（右括号多了）；栈顶类型对不上（比如 ( 配 ]）；扫描结束栈里还有剩（左括号多了）。三种都要判为不合法。',
    },
    {
      title: '为什么是 O(n)',
      body: '每个字符最多被压入一次、弹出一次，总操作数是字符数的两倍。空间最坏也是 O(n)——整串都是左括号时全部要留在栈里。',
    },
  ],
  pitfalls: [
    '判空必须在取栈顶之前。空栈取栈顶会直接报错。',
    '只检查"数量相等"是不够的，(() 和 ()) 数量都一样但不合法，必须看类型和顺序。',
    '扫描结束后一定要再检查栈是否为空，这一步最容易被忘。',
  ],
}