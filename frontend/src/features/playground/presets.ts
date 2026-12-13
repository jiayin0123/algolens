import { DEFAULT_CODE } from '../../types/playground'

export interface PlaygroundPreset {
  id: string
  label: string
  code: string
}

/**
 * 示例代码。
 *
 * 默认那条只有一句 print：先让人看到"运行 → 输出"这条链路成立，
 * 再决定要不要写复杂的东西。其余三条分别演示数组、二维表、图——
 * 也就是推断器最常命中的三种形态。
 */
export const PRESETS: PlaygroundPreset[] = [
  { id: 'hello', label: '说一声', code: DEFAULT_CODE },
  {
    id: 'sort',
    label: '冒泡排序',
    code: `def bubble(a):
    n = len(a)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a

data = [5, 2, 9, 1, 5, 6]
bubble(data)
print("排序后", data)
`,
  },
  {
    id: 'dp',
    label: '二维表',
    code: `rows, cols = 4, 5
dp = [[0] * cols for _ in range(rows)]
for i in range(rows):
    for j in range(cols):
        dp[i][j] = i * j
print(dp[rows - 1][cols - 1])
`,
  },
  {
    id: 'bfs',
    label: '图的遍历',
    code: `adj = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"], "E": []}
queue = ["A"]
seen = set()
while queue:
    node = queue.pop(0)
    if node in seen:
        continue
    seen.add(node)
    queue.extend(adj[node])
print(sorted(seen))
`,
  },
]
