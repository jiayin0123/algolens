import { DEFAULT_CODE } from '../../types/playground'
import { getContent } from './content'
import { DEFAULT_INPUT } from './data/bubbleSort'

const DEFAULT_BRACKETS = '{[()]}'
const DEFAULT_TARGET = 42
const DEFAULT_JOSEPHUS = { n: 6, k: 3 }
const DEFAULT_GRAPH = {
  edges: 'A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2',
  start: 'A',
}

const py = (value: unknown) => JSON.stringify(value)

/**
 * 练习场骨架只放示例输入和 TODO，不直接给答案。
 * 用户在算法库看懂以后，至少要自己把 solve 写出来一次。
 */
export function practiceStarter(slug: string | null): string {
  const content = slug ? getContent(slug) : undefined
  if (!content) return DEFAULT_CODE

  const kind = content.inputKind ?? 'array'
  const name = content.title
  const head = [
    `# 练习：${name}`,
    '# 这是示例输入和函数骨架，不是参考答案。',
    '# 可以改输入，也可以自己调用 trace.* 记录每一步。',
  ]

  if (kind === 'text' || kind === 'brackets') {
    const text = content.defaultText ?? (kind === 'brackets' ? DEFAULT_BRACKETS : '')
    return [
      ...head,
      `text = ${py(text)}`,
      '',
      'def solve(text):',
      `    # TODO: 实现「${name}」`,
      '    return text',
      '',
      'print(solve(text))',
      '',
    ].join('\n')
  }

  if (kind === 'graph') {
    const edges = content.defaultEdges ?? DEFAULT_GRAPH.edges
    const start = content.defaultStart ?? DEFAULT_GRAPH.start
    return [
      ...head,
      `edges = ${py(edges)}`,
      `start = ${py(start)}`,
      '',
      'def solve(edges, start):',
      `    # TODO: 实现「${name}」`,
      '    return []',
      '',
      'print(solve(edges, start))',
      '',
    ].join('\n')
  }

  if (kind === 'josephus') {
    return [
      ...head,
      `n = ${DEFAULT_JOSEPHUS.n}`,
      `k = ${DEFAULT_JOSEPHUS.k}`,
      '',
      'def solve(n, k):',
      `    # TODO: 实现「${name}」`,
      '    return 0',
      '',
      'print(solve(n, k))',
      '',
    ].join('\n')
  }

  const base = content.defaultItems ?? DEFAULT_INPUT
  const items = kind === 'search' ? [...base].sort((a, b) => a - b) : base
  const targetLine = kind === 'search' || kind === 'tree-target' ? `target = ${DEFAULT_TARGET}` : ''
  const args = targetLine ? 'items, target' : 'items'
  const returnValue = kind === 'search' ? '-1' : 'items'

  return [
    ...head,
    `items = ${py(items)}`,
    ...(targetLine ? [targetLine] : []),
    '',
    `def solve(${args}):`,
    `    # TODO: 实现「${name}」`,
    `    return ${returnValue}`,
    '',
    `print(solve(${args}))`,
    '',
  ].join('\n')
}
