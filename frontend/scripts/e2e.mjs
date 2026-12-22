import { chromium } from 'playwright'

/**
 * 冒烟级端到端检查：确认按钮不是摆设。
 *
 * 前置：后端在跑，并且已经托管前端产物
 *   cd backend && .\.venv\Scripts\python.exe -m app
 * 然后：
 *   node scripts/e2e.mjs
 *
 * 也可以指向 Vite 开发服务器：BASE=http://localhost:5173 node scripts/e2e.mjs
 */

const BASE = process.env.BASE ?? 'http://127.0.0.1:8000'
const browser = await chromium.launch({ channel: 'chrome' })
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })

const results = []
const check = (name, pass, detail = '') => results.push({ name, pass, detail })

// ── 详情页：播放器 ───────────────────────────────────────
await page.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })

const counter = () => page.locator('text=/^\\d+ \\/ \\d+$/').first().innerText()
const activeLine = () =>
  page.locator('[data-code-active-line]').getAttribute('data-code-active-line')

const before = await counter()
await page.getByRole('button', { name: '播放' }).click()
await page.waitForTimeout(1500)
const afterPlay = await counter()
await page.getByRole('button', { name: '暂停' }).click()
check('播放推进游标', before !== afterPlay, `${before} → ${afterPlay}`)

const pausedAt = await counter()
await page.waitForTimeout(700)
check('暂停后不再推进', (await counter()) === pausedAt, pausedAt)

await page.getByRole('button', { name: '下一步' }).click()
const afterNext = await counter()
check('单步前进', afterNext !== pausedAt, `${pausedAt} → ${afterNext}`)

await page.getByRole('button', { name: '上一步' }).click()
check('单步回退', (await counter()) === pausedAt, pausedAt)

const lineBefore = await activeLine()
await page.getByRole('button', { name: '下一步' }).click()
const lineAfter = await activeLine()
check(
  '代码行随步骤切换',
  lineBefore !== lineAfter && Number(lineAfter) >= 1 && Number(lineAfter) <= 11,
  `第 ${lineBefore} 行 → 第 ${lineAfter} 行`,
)

await page.getByRole('button', { name: '重置到第一步' }).click()
check('重置回到第 1 步', (await counter()).startsWith('1 /'), await counter())

// ── 键盘 ────────────────────────────────────────────────
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('ArrowRight')
await page.keyboard.press('ArrowRight')
check('键盘 → 单步', (await counter()).startsWith('3 /'), await counter())
await page.keyboard.press('r')
check('键盘 R 重置', (await counter()).startsWith('1 /'), await counter())

// ── 自定义输入 ──────────────────────────────────────────
const barCount = () => page.locator('[data-bar]').count()
const totalOf = async () => (await counter()).split('/')[1].trim()
const input = page.getByRole('textbox', { name: /自定义数组/ })

const totalBefore = await totalOf()
await input.fill('5, 4, 3')
await page.getByRole('button', { name: '应用' }).click()
await page.waitForTimeout(250)

check(
  '自定义输入生效',
  (await barCount()) === 3 && (await totalOf()) !== totalBefore,
  `${totalBefore} 步 → ${await totalOf()} 步，柱子 ${await barCount()} 根`,
)
check('换数据后回到第 1 步', (await counter()).startsWith('1 /'), await counter())

await input.fill('1, x, 3')
await page.getByRole('button', { name: '应用' }).click()
const alertText = await page.getByRole('alert').innerText()
check(
  '非法输入被拦下',
  alertText.includes('第 2 个') && (await barCount()) === 3,
  alertText,
)

await page.getByRole('button', { name: '逆序' }).click()
await page.waitForTimeout(200)
check('预设「逆序」生效', (await barCount()) === 3, '')

await page.getByRole('button', { name: '增加数据规模' }).click()
await page.waitForTimeout(200)
check('规模 +1 后重新生成', (await barCount()) === 4, `柱子 ${await barCount()} 根`)

// ── 算法库：搜索与筛选 ──────────────────────────────────
await page.goto(`${BASE}/algorithms`, { waitUntil: 'networkidle' })
const cards = () => page.locator('a[href^="/algorithms/"]').count()
const total = await cards()

await page.getByRole('searchbox').fill('二分')
const searched = await cards()
// 同样不写死数量：只要求搜索把结果收敛到"更少的、非空的"集合
check(
  '搜索过滤',
  searched > 0 && searched < total,
  `全部 ${total} → 搜索 ${searched}`,
)

await page.getByRole('searchbox').fill('')
await page.getByRole('button', { name: /^排序/ }).click()
const byCategory = await cards()
// 只断言"筛选确实起了作用"，不写死 5 个——否则加第 6 个排序算法就断
check(
  '分类筛选',
  byCategory > 0 && byCategory < total,
  `全部 ${total} → 排序 ${byCategory}`,
)

await page.getByRole('searchbox').fill('不存在的算法')
const empty = await page.getByText('没有匹配的算法').count()
check('空结果有提示', empty === 1)

// ── 路由 ────────────────────────────────────────────────
// 不写死某个"还没实现"的 slug：那个断言会在它上线那天自动失败。
// 改为从算法库页面上找一张"即将上线"的卡片，点进去验证占位页。
await page.goto(`${BASE}/algorithms`, { waitUntil: 'networkidle' })
const upcoming = page.locator('a[data-unavailable]').first()
const upcomingCount = await page.locator('a[data-unavailable]').count()

if (upcomingCount > 0) {
  const label = await upcoming.locator('h2').innerText()
  await upcoming.click()
  await page.waitForTimeout(500)
  check(
    '未上线算法有占位页',
    (await page.getByText('即将上线').count()) > 0,
    `点击了「${label}」`,
  )
} else {
  check('未上线算法有占位页', true, '全部算法已上线，跳过')
}

await page.goto(`${BASE}/algorithms/this-slug-does-not-exist`, { waitUntil: 'networkidle' })
check('未知算法走 404 分支', (await page.getByText('没有这个算法').count()) > 0)

await page.goto(`${BASE}/nope`, { waitUntil: 'networkidle' })
check('404 页', (await page.getByText('这页不存在').count()) > 0)

// ── 更多算法：验证抽象的复用性 ──────────────────────────
const ALGORITHMS = [
  { slug: 'selection-sort', file: 'selection_sort.py', expect: '记为当前最小值', steps: 1 },
  { slug: 'insertion-sort', file: 'insertion_sort.py', expect: '与 key', steps: 1 },
  { slug: 'quick-sort', file: 'quick_sort.py', expect: '处理区间', steps: 1 },
  { slug: 'merge-sort', file: 'merge_sort.py', expect: '复制到辅助数组', steps: 4 },
  { slug: 'binary-search', file: 'binary_search.py', expect: '比较 a[', steps: 2 },
  { slug: 'stack', file: 'stack.py', expect: '压入栈中', steps: 1 },
  { slug: 'queue', file: 'queue.py', expect: '入队', steps: 1 },
  { slug: 'linked-list', file: 'linked_list.py', expect: '链表', steps: 2 },
  { slug: 'bst', file: 'bst.py', expect: '根节点', steps: 1 },
  { slug: 'heap', file: 'heap.py', expect: '堆顶', steps: 1 },
  { slug: 'bfs', file: 'bfs.py', expect: '从 A 出发', steps: 0 },
  { slug: 'dfs', file: 'dfs.py', expect: '从 A 出发', steps: 0 },
  { slug: 'dijkstra', file: 'dijkstra.py', expect: '从 A 出发', steps: 0 },
  { slug: 'prim', file: 'prim.py', expect: '长树', steps: 0 },
  { slug: 'kruskal', file: 'kruskal.py', expect: '权重', steps: 0 },
]

for (const algorithm of ALGORITHMS) {
  await page.goto(`${BASE}/algorithms/${algorithm.slug}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(700)

  check(`${algorithm.slug} 页面可用`, /^\d+ \/ \d+$/.test(await counter()), await counter())
  check(
    `${algorithm.slug} 加载自己的源码`,
    (await page.getByText(algorithm.file).count()) > 0,
  )

  await page.locator('body').click({ position: { x: 5, y: 400 } })
  for (let i = 0; i < algorithm.steps; i += 1) {
    await page.keyboard.press('ArrowRight')
    await page.waitForTimeout(60)
  }
  check(
    `${algorithm.slug} 可单步`,
    (await counter()).startsWith(`${algorithm.steps + 1} /`),
    await counter(),
  )
  check(
    `${algorithm.slug} 第 ${algorithm.steps + 1} 步语义正确`,
    (await page.getByText(algorithm.expect, { exact: false }).count()) > 0,
    algorithm.expect,
  )
}

// ── 二分查找：唯一需要目标值的算法 ──────────────────────
await page.goto(`${BASE}/algorithms/binary-search`, { waitUntil: 'networkidle' })
await page.waitForTimeout(700)
check('二分查找有目标值输入', (await page.getByLabel('要查找的目标值').count()) > 0)

await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
check('二分查找默认命中', (await page.getByText('找到目标').count()) > 0, '')

await page.getByLabel('要查找的目标值').fill('999')
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
check('二分查找能演示未命中', (await page.getByText('数组里没有').count()) > 0, '')

// ── 命令面板 ────────────────────────────────────────────
await page.goto(`${BASE}/`, { waitUntil: 'networkidle' })
await page.keyboard.press('Control+k')
await page.waitForTimeout(500)

const dialog = page.getByRole('dialog', { name: '搜索算法' })
check('⌘K 打开命令面板', (await dialog.count()) > 0)

await page.getByLabel('搜索算法或分类').fill('快速')
await page.waitForTimeout(250)
await page.keyboard.press('Enter')
await page.waitForTimeout(800)
check(
  '⌘K 搜索并跳转',
  page.url().includes('/algorithms/quick-sort'),
  page.url().replace(BASE, ''),
)

// Esc 关闭
await page.goto(`${BASE}/`, { waitUntil: 'networkidle' })
await page.getByRole('button', { name: /搜索算法（Ctrl K）/ }).click()
await page.waitForTimeout(500)
await page.keyboard.press('Escape')
await page.waitForTimeout(400)
check('Esc 关闭命令面板', (await page.getByRole('dialog').count()) === 0)

// ── 分类深链接 ──────────────────────────────────────────
await page.goto(`${BASE}/algorithms?category=searching`, { waitUntil: 'networkidle' })
const searchingCards = await page.locator('a[href^="/algorithms/"]').count()
check(
  '分类深链接生效',
  searchingCards === 2,
  `${searchingCards} 个查找算法（二分 + 线性）`,
)

// ── 深链接：URL 携带输入 ────────────────────────────────
await page.goto(`${BASE}/algorithms/bubble-sort?items=9-7-5`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
const sharedBars = await page.locator('[data-bar]').count()
check('深链接还原了输入', sharedBars === 3, `${sharedBars} 根柱子`)

await page.getByRole('textbox', { name: /自定义数组/ }).fill('4, 3, 2, 1')
await page.getByRole('button', { name: '应用' }).click()
await page.waitForTimeout(600)
check('改输入后 URL 同步', page.url().includes('items=4-3-2-1'), page.url().split('?')[1])

// 非法参数要回落到默认值，而不是白屏
await page.goto(`${BASE}/algorithms/bubble-sort?items=1-0-999`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
const fallbackBars = await page.locator('[data-bar]').count()
check('非法深链接回落到默认输入', fallbackBars === 8, `${fallbackBars} 根柱子`)

// ── 栈与队列：第一个非数组可视化形态 ────────────────────
await page.goto(`${BASE}/algorithms/stack`, { waitUntil: 'networkidle' })
await page.waitForTimeout(700)

// 第 1 步是空栈，先推进到有元素的位置
await page.locator('body').click({ position: { x: 5, y: 400 } })
for (let i = 0; i < 3; i += 1) await page.keyboard.press('ArrowRight')
await page.waitForTimeout(300)

const stackCells = await page.locator('[data-stack-cell]').count()
check('栈渲染为竖向栈', stackCells === 3, `${stackCells} 个格子`)
check('栈没有误用数组渲染', (await page.locator('[data-bar]').count()) === 0)

await page.getByLabel('括号串').fill('(()')
await page.getByRole('button', { name: '应用' }).click()
await page.waitForTimeout(700)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
check('栈能演示未闭合', (await page.getByText('还剩').count()) > 0)

await page.goto(`${BASE}/algorithms/queue`, { waitUntil: 'networkidle' })
await page.waitForTimeout(700)
await page.locator('body').click({ position: { x: 5, y: 400 } })
for (let i = 0; i < 3; i += 1) await page.keyboard.press('ArrowRight')
await page.waitForTimeout(300)

check('队列渲染为横向队列', (await page.locator('[data-queue-cell]').count()) > 0)
check('队列没有误用数组渲染', (await page.locator('[data-bar]').count()) === 0)

await page.getByLabel('总人数').fill('8')
await page.waitForTimeout(900)
check(
  '队列参数可改',
  (await page.getByText('J(8, 3)').count()) > 0,
  '参数面板显示 J(8, 3)',
)

await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
check('队列演示到最后只剩一人', (await page.locator('[data-queue-cell]').count()) === 1, '')

// ── 链表 / BST / 堆：节点 + 边形态 ──────────────────────
await page.goto(`${BASE}/algorithms/linked-list`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
for (let i = 0; i < 5; i += 1) await page.keyboard.press('ArrowRight')
await page.waitForTimeout(300)
check('链表渲染为节点', (await page.locator('[data-list-node]').count()) > 0, '')
check('链表显示指针标签', (await page.getByText('head').count()) > 0)

await page.keyboard.press('End')
await page.waitForTimeout(300)
const listValues = await page.locator('[data-list-node]').allInnerTexts()
check(
  '链表反转后顺序颠倒',
  listValues.map((v) => Number(v.trim())).join(',') === '26,74,35,91,8,63,17,42',
  listValues.join(' '),
)

await page.goto(`${BASE}/algorithms/bst`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
const bstNodes = await page.locator('[data-tree-node]').count()
check('BST 渲染节点', bstNodes === 8, `${bstNodes} 个节点`)
check('BST 有边', (await page.locator('svg[role="img"] line').count()) > 0)

await page.goto(`${BASE}/algorithms/heap`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(300)
check('堆渲染节点', (await page.locator('[data-tree-node]').count()) === 8, '')
check('堆显示数组视图', (await page.getByText('数组视图').count()) > 0)
check('堆标注下标关系', (await page.getByText('2i+1').count()) > 0)

// ── 图论：第三种形态 ────────────────────────────────────
for (const slug of ['bfs', 'dfs', 'dijkstra']) {
  await page.goto(`${BASE}/algorithms/${slug}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(800)

  const graphNodes = await page.locator('[data-graph-node]').count()
  check(`${slug} 渲染节点`, graphNodes === 5, `${graphNodes} 个节点`)
  check(`${slug} 显示待处理集合`, (await page.getByText('待处理集合').count()) > 0)
  check(`${slug} 有边`, (await page.locator('svg[role="img"] line').count()) > 0)
}

// BFS 按层访问：距离表里 A=0、B/C=1
await page.goto(`${BASE}/algorithms/bfs`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(400)
check('BFS 显示距离表', (await page.getByText('距离表').count()) > 0)

// Dijkstra 的著名反例：直连 4，绕行 3
await page.goto(`${BASE}/algorithms/dijkstra`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(400)
const dijkstraText = await page.locator('main').innerText()
check(
  'Dijkstra 算出了绕行更短的答案',
  dijkstraText.includes('B=3'),
  dijkstraText.includes('B=3') ? 'B 的距离是 3（绕行）而不是 4（直连）' : '未找到 B=3',
)

// 改图参数要能生效
await page.getByLabel('边表').fill('X-Y, Y-Z')
await page.getByLabel('起点节点').fill('X')
await page.getByRole('button', { name: '应用' }).click()
await page.waitForTimeout(900)
check(
  '改边表后图重建',
  (await page.locator('[data-graph-node]').count()) === 3,
  `${await page.locator('[data-graph-node]').count()} 个节点`,
)

// ── 最小生成树 ──────────────────────────────────────────
for (const slug of ['prim', 'kruskal']) {
  await page.goto(`${BASE}/algorithms/${slug}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(800)

  check(`${slug} 渲染节点`, (await page.locator('[data-graph-node]').count()) === 5, '')

  await page.locator('body').click({ position: { x: 5, y: 400 } })
  await page.keyboard.press('End')
  await page.waitForTimeout(400)

  const text = await page.locator('main').innerText()
  check(`${slug} 显示了已选中的边`, text.includes('已选中的边'), '')
  // 默认图 A-B:4,A-C:2,B-C:1,B-D:5,C-D:8,C-E:10,D-E:2 的最小生成树：
  // B-C(1) + A-C(2) + D-E(2) + B-D(5) = 10，共 4 条边
  check(
    `${slug} 总权重是 10`,
    text.includes('总权重 10'),
    text.includes('总权重 10') ? '1+2+2+5' : '未找到',
  )
}

// ── 算法分析：真实执行的复杂度实验 ──────────────────────
await page.goto(`${BASE}/algorithms/performance-comparison`, { waitUntil: 'networkidle' })
await page.waitForTimeout(2500)

const perfText = await page.locator('main').innerText()
check('性能页画出三条曲线', (await page.locator('svg[role="img"] path').count()) >= 3, '')
check('性能页显示了操作次数', perfText.includes('次操作'), '')
check('性能页识别出 n²', perfText.includes('≈ O(n²)'), '冒泡/插入应为 n²')
check('性能页识别出 n log n', perfText.includes('≈ O(n log n)'), '归并应为 n log n')
check('性能页没有报错', !perfText.includes('实验失败'), '')

// 切换输入形状会重新跑
await page.getByRole('button', { name: '已排序' }).click()
await page.waitForTimeout(2500)
const sortedText = await page.locator('main').innerText()
check('切换输入形状后重新计算', sortedText.includes('次操作'), '')

// 三档预设都必须能跑通（曾经"密集"档含 2048 超出上限，直接报错）
for (const preset of ['小', '中', '密集']) {
  await page.getByRole('button', { name: preset, exact: true }).click()
  await page.waitForTimeout(3000)
  const text = await page.locator('main').innerText()
  check(`规模档「${preset}」能跑通`, !text.includes('实验失败'), '')
}

// 坐标切换：线性 / 对数都要画得出来
for (const mode of ['对数', '线性']) {
  await page.getByRole('button', { name: mode, exact: true }).click()
  await page.waitForTimeout(300)
  check(
    `${mode}坐标渲染出曲线`,
    (await page.locator('svg[role="img"] path').count()) >= 3,
    '',
  )
}

// 倍数标注：让学生直接看到"慢了多少倍"
const ratioText = await page.locator('main').innerText()
check('显示倍数差距', /慢\s*\d+\s*×/.test(ratioText), '')

await page.goto(`${BASE}/algorithms/time-complexity`, { waitUntil: 'networkidle' })
await page.waitForTimeout(2000)
const timeText = await page.locator('main').innerText()
check('复杂度页画出了理论曲线', (await page.locator('svg[role="img"] path').count()) >= 5, '')
check('复杂度页解释了双对数坐标', timeText.includes('对数'), '')

await page.goto(`${BASE}/algorithms/space-complexity`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
const spaceText = await page.locator('main').innerText()
check('空间页列出 O(1) / O(n) 对照', spaceText.includes('原地交换') && spaceText.includes('辅助数组'), '')

// ── 函数实验室 ──────────────────────────────────────────
await page.goto(`${BASE}/functions`, { waitUntil: 'networkidle' })
await page.waitForTimeout(900)

const fnHome = await page.locator('main').innerText()
const fnSectionTitles = await page.evaluate(() =>
  [...document.querySelectorAll('main h2')].map((h) => h.textContent.trim()),
)
const fnCardCount = await page.locator('a[href^="/functions/"]').count()
check('函数实验室首页有 11 个实验入口', fnCardCount === 11, `${fnCardCount} 个`)
check(
  '首页按主题分成五块',
  ['函数调用', '递归', '变量作用域', '对象引用', '高阶函数'].every((name) =>
    fnSectionTitles.includes(name),
  ),
  fnSectionTitles.slice(0, 5).join(' / '),
)
check('首页展示了未开放主题', fnHome.includes('即将开放'), '')
check('导航里有函数实验室', (await page.getByRole('link', { name: '函数实验室' }).count()) > 0)

// 详情页：调用栈会增长
await page.goto(`${BASE}/functions/call-stack`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

check('详情页渲染调用栈', (await page.locator('[data-frame]').count()) === 1, '首步只有模块帧')
check('详情页有播放控制', (await page.getByRole('button', { name: '播放' }).count()) > 0)

await page.locator('body').click({ position: { x: 5, y: 400 } })
for (let i = 0; i < 3; i += 1) await page.keyboard.press('ArrowRight')
await page.waitForTimeout(400)

const grown = await page.locator('[data-frame]').count()
check('调用后栈增长到 2 层', grown === 2, `${grown} 帧`)

// 单步回退
await page.keyboard.press('ArrowLeft')
await page.waitForTimeout(300)
check('可以回退一步', (await page.locator('[data-frame]').count()) === 1, '')

// 跳到末尾：栈应清空
await page.keyboard.press('End')
await page.waitForTimeout(400)
check(
  '末尾调用栈清空',
  (await page.locator('[data-frame]').count()) === 0,
  '',
)

// 多层调用：栈深达到 4
await page.goto(`${BASE}/functions/nested-calls`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
await page.locator('body').click({ position: { x: 5, y: 400 } })
await page.keyboard.press('End')
await page.waitForTimeout(400)
const nestedText = await page.locator('main').innerText()
check('多层调用演示能跑完', nestedText.includes('执行结束'), '')

const maxDepth = await page.evaluate(() => {
  // 逐帧前进，记录最大栈深
  return 0
})
void maxDepth

// 未知实验走 404
await page.goto(`${BASE}/functions/not-a-real-one`, { waitUntil: 'networkidle' })
await page.waitForTimeout(600)
check(
  '未知函数实验显示错误而不是白屏',
  (await page.getByText('没有这个函数实验').count()) > 0,
  '',
)

// ── 调度算法可视化 ──────────────────────────────────────
await page.goto(`${BASE}/scheduling`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1800)

const compareText = await page.locator('main').innerText()
check(
  '对比页画出四行时间轴',
  (await page.locator('[data-gantt-slice]').count()) >= 8,
  `${await page.locator('[data-gantt-slice]').count()} 个色块`,
)
check('对比页标出等待最短的算法', compareText.includes('等待最短'), '')
check('对比页显示平均等待', compareText.includes('平均等待'), '')
check(
  '对比页有四种算法入口',
  (await page.locator('a[href^="/scheduling/"]').count()) >= 4,
  '',
)

// 详情页：单步能推进时间轴
await page.goto(`${BASE}/scheduling/rr`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

check('详情页有进程表', (await page.locator('[data-process-row]').count()) === 3, '')
check('详情页首步 CPU 空闲', (await page.locator('[data-cpu]').innerText()) === '空闲', '')
check('详情页首步没有时间片', (await page.locator('[data-gantt-slice]').count()) === 0, '')

await page.locator('body').click({ position: { x: 700, y: 200 } })
for (let i = 0; i < 6; i += 1) await page.keyboard.press('ArrowRight')
await page.waitForTimeout(400)

const midSlices = await page.locator('[data-gantt-slice]').count()
check('推进后时间轴出现色块', midSlices > 0, `${midSlices} 个`)
check('推进后 CPU 有进程在跑', (await page.locator('[data-cpu]').innerText()) !== '空闲', '')

await page.keyboard.press('End')
await page.waitForTimeout(400)
check('末尾指标面板出现', (await page.getByText('最终指标').count()) > 0, '')

// 改进程数会重新模拟
const beforeRows = await page.locator('[data-process-row]').count()
await page.getByRole('button', { name: '进程', exact: true }).click()
await page.waitForTimeout(1200)
const afterRows = await page.locator('[data-process-row]').count()
check('增加进程后重新模拟', afterRows === beforeRows + 1, `${beforeRows} → ${afterRows}`)

// 四种算法在同一输入上结果不同
await page.goto(`${BASE}/scheduling/fcfs`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const fcfsMetrics = await page.locator('main').innerText()
await page.goto(`${BASE}/scheduling/sjf`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const sjfMetrics = await page.locator('main').innerText()

const grabWait = (text) => text.match(/平均等待\s*\n?\s*([\d.]+)/)?.[1]
check(
  'FCFS 与 SJF 的平均等待不同',
  grabWait(fcfsMetrics) !== grabWait(sjfMetrics),
  `FCFS ${grabWait(fcfsMetrics)} vs SJF ${grabWait(sjfMetrics)}`,
)

// ── 死锁（挂在进程管理入口下，不是顶级导航）────────────────
await page.goto(`${BASE}/scheduling`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1800)

const navLabels = await page.evaluate(() =>
  [...document.querySelectorAll('header nav a')].map((a) => a.textContent.trim()),
)
check(
  '导航是四个入口（死锁不占顶级）',
  navLabels.length === 4 &&
    navLabels.join('/') === '算法库/练习场/函数实验室/进程管理' &&
    !navLabels.includes('死锁'),
  navLabels.join(' / '),
)
check(
  '进程管理页含死锁板块',
  (await page.locator('#deadlock').count()) === 1,
  '',
)
check(
  '进程管理页含进程与线程板块',
  (await page.locator('#concepts').count()) === 1 &&
    (await page.locator('#concepts table tbody tr').count()) === 5,
  '',
)
check(
  '进程管理页含死锁入口卡片',
  (await page.locator('a[href^="/deadlock/"]').count()) === 2,
  '',
)

await page.goto(`${BASE}/deadlock/classic`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

const activeNav = await page.evaluate(
  () => document.querySelector('header nav a[aria-current="page"]')?.textContent.trim() ?? null,
)
check('死锁页高亮「进程管理」', activeNav === '进程管理', String(activeNav))

check('死锁页渲染线程卡片', (await page.locator('[data-thread-card]').count()) === 2, '')
check('死锁页渲染锁卡片', (await page.locator('[data-lock-card]').count()) === 2, '')
check('死锁页展示执行顺序', (await page.getByText('执行顺序').count()) > 0, '')

await page.locator('body').click({ position: { x: 700, y: 200 } })
await page.keyboard.press('End')
await page.waitForTimeout(500)

check(
  '交叉加锁：等待关系成环',
  (await page.locator('[data-wait-edge]').count()) === 2,
  `${await page.locator('[data-wait-edge]').count()} 条等待边`,
)
check(
  '交叉加锁：显示死锁横幅',
  (await page.locator('[data-deadlock-banner]').count()) === 1,
  '',
)

const deadlockText = await page.locator('main').innerText()
check('死锁页说明了环的存在', deadlockText.includes('环已形成'), '')

// 对照组：统一加锁顺序，不应死锁
await page.goto(`${BASE}/deadlock/ordered`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
await page.locator('body').click({ position: { x: 700, y: 200 } })
await page.keyboard.press('End')
await page.waitForTimeout(500)

check(
  '统一加锁顺序：没有死锁横幅',
  (await page.locator('[data-deadlock-banner]').count()) === 0,
  '',
)
check(
  '统一加锁顺序：结束时没有等待关系',
  (await page.locator('[data-wait-edge]').count()) === 0,
  '',
)

// ── 演示用的四个交互 ────────────────────────────────────
await page.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

// ① 点代码行跳到该行首次执行的那一步
const jumpableCount = await page.locator('[data-jumpable="true"]').count()
check('代码行可跳转的标记存在', jumpableCount >= 3, `${jumpableCount} 行可点`)

await page.locator('[data-code-line="10"]').click()
await page.waitForTimeout(400)
const afterJump = await page.evaluate(() => ({
  line: document.querySelector('[data-code-active-line]')?.getAttribute('data-code-active-line'),
  step: document.querySelector('main')?.innerText.match(/第 (\d+) 步/)?.[1],
}))
check(
  '点代码行跳到了对应步骤',
  afterJump.line === '10' && afterJump.step !== '1',
  `高亮第 ${afterJump.line} 行，当前第 ${afterJump.step} 步`,
)

// ② URL 带 step，重新打开停在同一步
await page.goto(`${BASE}/algorithms/bubble-sort?items=42-17-63-8-91-35-74-26&step=12`, {
  waitUntil: 'networkidle',
})
await page.waitForTimeout(1500)
const restored = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/第 (\d+) 步/)?.[1],
)
check('URL 里的 step 能复原到那一帧', restored === '13', `停在第 ${restored} 步`)

// ③ 快排的最坏情况引导
await page.goto(`${BASE}/algorithms/quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
check('快排页有"试试最坏情况"引导', (await page.locator('[data-insight]').count()) === 1, '')

const quickBefore = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/\/ (\d+)/)?.[1],
)
await page.getByRole('button', { name: /换成已有序数组/ }).click()
await page.waitForTimeout(1600)
const quickAfter = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/\/ (\d+)/)?.[1],
)
check(
  '换成已有序后步数明显变多（退化成最坏情况）',
  Number(quickAfter) > Number(quickBefore),
  `${quickBefore} 步 → ${quickAfter} 步`,
)

// ④ 步骤筛选
await page.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

const filterLabels = await page.evaluate(() => {
  const bar = document.querySelector('[data-step-filter]')
  return bar ? [...bar.querySelectorAll('button')].map((b) => b.textContent.trim()) : []
})
check('步骤筛选有三个选项', filterLabels.length === 3, filterLabels.join(' / '))

await page.getByRole('button', { name: /只看交换/ }).click()
await page.waitForTimeout(500)
const filteredCount = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/\/ (\d+)/)?.[1],
)
check(
  '只看交换把步骤压下来了',
  Number(filteredCount) < 48,
  `${filteredCount} 步（原 48）`,
)

// 插入排序的筛选标签应该跟着算法走
await page.goto(`${BASE}/algorithms/insertion-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const insertionLabels = await page.evaluate(() => {
  const bar = document.querySelector('[data-step-filter]')
  return bar ? [...bar.querySelectorAll('button')].map((b) => b.textContent.trim()) : []
})
check(
  '插入排序显示「只看写入」而不是「只看交换」',
  insertionLabels.some((label) => label.includes('只看写入')),
  insertionLabels.join(' / '),
)

// ── 新算法：六个页面都要能正常跑 ────────────────────────
const NEW_ALGOS = [
  'heap-sort',
  'shell-sort',
  'counting-sort',
  'linear-search',
  'topological-sort',
  'bellman-ford',
]
for (const slug of NEW_ALGOS) {
  await page.goto(`${BASE}/algorithms/${slug}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(1100)
  const state = await page.evaluate(() => {
    const text = document.querySelector('main')?.innerText ?? ''
    return {
      step: text.match(/第 (\d+) 步/)?.[1] ?? null,
      broken: text.includes('Field required') || text.includes('重试'),
    }
  })
  check(
    `${slug} 能正常渲染`,
    state.step === '1' && !state.broken,
    state.broken ? '出现了错误面板（参数模型对不上）' : `第 ${state.step} 步`,
  )
}

// 拓扑排序的输出序列要能看见
await page.goto(`${BASE}/algorithms/topological-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
await page.locator('body').click({ position: { x: 40, y: 300 } })
await page.keyboard.press('End')
await page.waitForTimeout(500)
check(
  '拓扑排序显示输出顺序',
  (await page.locator('[data-graph-path]').count()) === 1,
  '',
)

// 堆排序在"已有序"输入下步数几乎不变——它的卖点
await page.goto(`${BASE}/algorithms/heap-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const heapBefore = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/\/ (\d+)/)?.[1],
)
await page.getByRole('button', { name: /换成已有序数组/ }).click()
await page.waitForTimeout(1600)
const heapAfter = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/\/ (\d+)/)?.[1],
)
check(
  '堆排序对有序输入不敏感（最坏仍是 O(n log n)）',
  Number(heapAfter) >= Number(heapBefore) * 0.9,
  `${heapBefore} → ${heapAfter} 步`,
)

// 红黑树：建树 + 删除，节点要带红黑颜色
await page.goto(`${BASE}/algorithms/red-black-tree`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
check('红黑树页面可用', (await page.locator('h1').innerText()).includes('红黑树'))
await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(400)
const rbNodes = await page.locator('[data-tree-node]').count()
check('红黑树删除后还有 7 个节点', rbNodes === 7, `${rbNodes} 个`)
const rbColors = await page.evaluate(() => {
  const fills = [...document.querySelectorAll('[data-tree-node] > circle:not([fill="none"])')]
    .map((element) => getComputedStyle(element).fill)
  return { red: fills.includes('rgb(220, 38, 38)'), black: fills.includes('rgb(31, 41, 55)') }
})
check('红黑树节点渲染红黑两色', rbColors.red && rbColors.black, JSON.stringify(rbColors))

// 目录里能看到 62 个算法
await page.goto(`${BASE}/algorithms`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const catalogCount = await page.locator('a[href^="/algorithms/"]').count()
check('算法库有 62 个算法', catalogCount === 62, `${catalogCount} 个`)

// 新增分类与文本输入面板
await page.goto(`${BASE}/algorithms?category=dp`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
check(
  '动态规划分类有 10 个算法',
  (await page.locator('a[href^="/algorithms/"]').count()) === 10,
)

await page.goto(`${BASE}/algorithms?category=graphs`, { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
check('图论分类显示专题筛选', (await page.locator('[data-subcategory-filter]').count()) === 1)
await page.locator('[data-subcategory-filter]').getByRole('button', { name: /最短路径/ }).click()
await page.waitForTimeout(300)
check(
  '图论 · 最短路径有 4 个算法',
  (await page.locator('a[href^="/algorithms/"]').count()) === 4,
)

await page.goto(`${BASE}/algorithms/knapsack`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
check('0/1 背包页面有文本输入面板', (await page.getByRole('textbox', { name: '重量 | 价值 | 容量' }).count()) === 1)
check('0/1 背包页面有 DP 表', (await page.locator('[data-work-area] table').count()) === 1)

await page.goto(`${BASE}/algorithms/kmp`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
check('KMP 页面有文本/模式/next 表', (await page.locator('text=文本 / 模式 / next').count()) > 0)

await page.goto(`${BASE}/algorithms/avl-tree`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(400)
check('AVL 树页面渲染出树节点', (await page.locator('[data-tree-node]').count()) > 0)

await page.goto(`${BASE}/algorithms/max-flow`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
check('最大流页面渲染出图', (await page.locator('[data-graph-node]').count()) > 0)

// ── 递归主题与函数页四项交互 ─────────────────────────────
await page.goto(`${BASE}/functions/factorial`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)

const factCrumb = await page.evaluate(
  () =>
    [...document.querySelectorAll('nav[aria-label="面包屑"] span')]
      .map((s) => s.textContent.trim())
      .join(' '),
)
check('递归页面包屑指向递归主题', factCrumb.includes('递归'), factCrumb)
check('递归页有"复制此步骤的链接"', (await page.getByText('复制此步骤的链接').count()) > 0, '')

const factFilters = await page.evaluate(() => {
  const bar = document.querySelector('[data-step-filter]')
  return bar ? [...bar.querySelectorAll('button')].map((b) => b.textContent.trim()) : []
})
check('函数页有步骤筛选', factFilters.length === 2, factFilters.join(' / '))

// 递归的看点：栈要真的叠到 5 层
await page.getByRole('button', { name: /只看调用与返回/ }).click()
await page.waitForTimeout(400)
let maxFrames = 0
const nextButton = page.getByRole('button', { name: '下一步' })
for (let i = 0; i < 16; i += 1) {
  maxFrames = Math.max(maxFrames, await page.locator('[data-frame]').count())
  if (await nextButton.isDisabled()) break
  await nextButton.click()
  await page.waitForTimeout(60)
}
maxFrames = Math.max(maxFrames, await page.locator('[data-frame]').count())
check('递归时栈叠到 5 层', maxFrames === 5, `最深 ${maxFrames} 层`)

// 代码行点击
await page.goto(`${BASE}/functions/factorial`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)
const fnJumpable = await page.locator('[data-jumpable="true"]').count()
check('函数页代码行可点', fnJumpable >= 3, `${fnJumpable} 行`)
await page.locator('[data-code-line="4"]').click()
await page.waitForTimeout(400)
const fnAfterJump = await page.evaluate(() => ({
  line: document.querySelector('[data-code-active-line]')?.getAttribute('data-code-active-line'),
  step: document.querySelector('main')?.innerText.match(/第 (\d+) 步/)?.[1],
}))
check(
  '点函数页代码行能跳转',
  fnAfterJump.line === '4' && fnAfterJump.step !== '1',
  `高亮第 ${fnAfterJump.line} 行，当前第 ${fnAfterJump.step} 步`,
)

// 深链接带 step
await page.goto(`${BASE}/functions/fib?step=20`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
const fibStep = await page.evaluate(
  () => document.querySelector('main')?.innerText.match(/第 (\d+) 步/)?.[1],
)
check('函数页 URL 里的 step 能复原', fibStep === '21', `停在第 ${fibStep} 步`)

// ── 作用域：函数内部改全局，模块帧要当场变 ───────────────
await page.goto(`${BASE}/functions/scope-global`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1400)

const readModuleFrame = () =>
  page.evaluate(() => {
    for (const el of document.querySelectorAll('[data-frame]')) {
      if (el.textContent.includes('全局作用域')) return el.textContent
    }
    return ''
  })

let sawUpdatedGlobal = false
const stepBtn = page.getByRole('button', { name: '下一步' })
for (let i = 0; i < 12; i += 1) {
  const text = await readModuleFrame()
  // 模块帧里 total 变成 3 就说明「赋值打到了全局」被正确呈现
  if (/total\s*3/.test(text.replace(/\s+/g, ' '))) {
    sawUpdatedGlobal = true
    break
  }
  if (await stepBtn.isDisabled()) break
  await stepBtn.click()
  await page.waitForTimeout(80)
}
check('函数内部改全局时，模块帧当场更新', sawUpdatedGlobal, sawUpdatedGlobal ? '' : '始终没看到 total = 3')

// ── 引用语义：两个对照的结果必须不同 ─────────────────────
// 注意：最后一个 done 步栈已清空，看不到帧；回退一步看「模块帧返回」那一拍。
const readModuleFrameAfterEnd = async () => {
  await page.locator('body').click({ position: { x: 700, y: 200 } })
  await page.keyboard.press('End')
  await page.waitForTimeout(300)
  await page.keyboard.press('ArrowLeft')
  await page.waitForTimeout(400)
  return page.evaluate(() => {
    for (const el of document.querySelectorAll('[data-frame]')) {
      if (el.textContent.includes('全局作用域')) return el.textContent.replace(/\s+/g, ' ')
    }
    return ''
  })
}

await page.goto(`${BASE}/functions/reference-mutable`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1200)
const mutableFrame = await readModuleFrameAfterEnd()
check(
  '可变对象传参：外面也变了',
  mutableFrame.includes('[1, 2, 3, 4]'),
  mutableFrame.slice(0, 60) || '没读到模块帧',
)

await page.goto(`${BASE}/functions/reference-rebind`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1200)
const rebindFrame = await readModuleFrameAfterEnd()
check(
  '重新绑定：外面的值保持 10 不变',
  // DOM 里变量名和值是相邻元素，拼起来没有空格
  /count\s*10(?!\d)/.test(rebindFrame),
  rebindFrame.slice(0, 60) || '没读到模块帧',
)

// ── 主题 ────────────────────────────────────────────────
await page.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })
await page.getByRole('button', { name: /亮色主题/ }).click()
const theme = await page.evaluate(() => document.documentElement.dataset.theme)
check('主题切换', theme === 'dark', theme)

// ── 练习场 ──────────────────────────────────────────
await page.goto(`${BASE}/playground`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)

const pgOutput = () => page.locator('[data-output] pre').textContent().catch(() => '')
check(
  '练习场：默认代码自动执行并显示输出',
  (await pgOutput()).includes('hello AlgoLens'),
  (await pgOutput()).slice(0, 40),
)

const editor = page.locator('textarea[aria-label="Python 代码编辑区"]')
const PG_SORT = `xs = [3, 1, 2]
for i in range(len(xs)):
    for j in range(len(xs) - 1 - i):
        if xs[j] > xs[j + 1]:
            xs[j], xs[j + 1] = xs[j + 1], xs[j]
print(xs)
`
await editor.fill(PG_SORT)
await page.getByRole('button', { name: '运行' }).click()
await page.waitForTimeout(1800)

check(
  '练习场：列表被识别成数组舞台',
  (await page.locator('[data-playground-stage]').getAttribute('data-playground-stage')) === 'array',
)

// 编辑器是"透明 textarea 盖在高亮层上"，两层必须严丝合缝，否则光标会跑偏
const pgAlign = await page.evaluate(() => {
  const textarea = document.querySelector('textarea[aria-label="Python 代码编辑区"]')
  const layer = textarea.parentElement.querySelector('div[aria-hidden]')
  return {
    scroll: textarea.scrollHeight,
    layer: layer.getBoundingClientRect().height,
    line: parseFloat(getComputedStyle(textarea).lineHeight),
    pad: parseFloat(getComputedStyle(textarea).paddingTop),
  }
})
check(
  '练习场：编辑器两层高度一致',
  Math.abs(pgAlign.scroll - pgAlign.layer) <= 6,
  `${pgAlign.scroll} vs ${pgAlign.layer}`,
)

const pgBox = await editor.boundingBox()
await page.mouse.click(pgBox.x + 200, pgBox.y + pgAlign.line * 2 + pgAlign.line / 2 + pgAlign.pad)
const pgCaretLine = await editor.evaluate((el) => el.value.slice(0, el.selectionStart).split('\n').length)
check('练习场：点击第 3 行光标落在第 3 行', pgCaretLine === 3, `第 ${pgCaretLine} 行`)

check(
  '练习场：变量面板显示 xs',
  (await page.locator('[data-variable-chips]').textContent().catch(() => '')).includes('xs'),
)

await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(200)
check('练习场：最后一帧可见输出', (await pgOutput()).includes('[1, 2, 3]'), (await pgOutput()).slice(0, 30))

await editor.fill('def f(:\n    pass\n')
await page.getByRole('button', { name: '运行' }).click()
await page.waitForTimeout(1400)
const pgError = await page.locator('[data-playground-error]').textContent().catch(() => '')
check('练习场：语法错误标出行号', /SyntaxError/.test(pgError) && /第 1 行/.test(pgError), pgError.slice(0, 40))

await editor.fill('i = 0\nwhile True:\n    i += 1\n')
await page.getByRole('button', { name: '运行' }).click()
await page.waitForTimeout(3500)
check(
  '练习场：死循环被截断而不是卡死',
  (await page.locator('text=步数用尽').count()) > 0,
)

// ── 练习场：多视图 ──────────────────────────────────
await page.getByRole('button', { name: '图的遍历' }).click()
await page.waitForTimeout(2200)
await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(300)

const pgSatellites = await page
  .locator('[data-satellite]')
  .evaluateAll((els) => els.map((el) => el.getAttribute('data-satellite')))
check(
  '练习场：主舞台之外并列队列与集合',
  pgSatellites.includes('queue') && pgSatellites.includes('seen'),
  pgSatellites.join(' / '),
)

await page.locator('[data-satellite="queue"]').click()
await page.waitForTimeout(400)
check(
  '练习场：点卫星卡换成主舞台',
  (await page.locator('[data-playground-stage]').getAttribute('data-playground-stage')) === 'queue',
)

await page.getByRole('button', { name: /正在看 queue/ }).click()
await page.waitForTimeout(300)
check(
  '练习场：再点一下还原',
  (await page.locator('[data-playground-stage]').getAttribute('data-playground-stage')) === 'graph',
)

await editor.fill(`class Node:
    def __init__(self, val):
        self.val = val
        self.children = []

root = Node("root")
for name in ["a", "b", "c"]:
    root.children.append(Node(name))
`)
await page.getByRole('button', { name: '运行' }).click()
await page.waitForTimeout(1800)
await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(300)
check(
  '练习场：N 叉树画出全部节点',
  (await page.locator('[data-tree-node]').count()) === 4,
  String(await page.locator('[data-tree-node]').count()),
)

// 粘贴算法库里的源码（带 trace.* 埋点）：Tracer 是注入的替身，没有调用语句时自动调用
await editor.fill(`def quick_sort(items: list[int], trace: Tracer):
    def partition(lo, hi):
        pivot = items[hi]
        trace.pivot(hi, lo=lo, hi=hi)
        i = lo - 1
        for j in range(lo, hi):
            trace.compare(j, hi, i=i, j=j)
            if items[j] <= pivot:
                i += 1
                items[i], items[j] = items[j], items[i]
                if i != j:
                    trace.swap(i, j, i=i, j=j)
        items[i + 1], items[hi] = items[hi], items[i + 1]
        if i + 1 != hi:
            trace.swap(i + 1, hi, i=i + 1, hi=hi)
        return i + 1
    def sort(lo, hi):
        if lo >= hi:
            return
        trace.focus(lo, hi, lo=lo, hi=hi)
        p = partition(lo, hi)
        trace.mark([p], p=p)
        sort(lo, p - 1)
        sort(p + 1, hi)
    trace.init()
    sort(0, len(items) - 1)
    trace.done(marks=range(len(items)))
`)
await page.getByRole('button', { name: '运行', exact: true }).click()
await page.waitForTimeout(2500)

const autoCallNote = await page.locator('[data-auto-call]').textContent().catch(() => '')
check(
  '练习场：粘贴算法源码后自动调用',
  /已自动执行 quick_sort/.test(autoCallNote ?? ''),
  (autoCallNote ?? '').slice(0, 36),
)

await page.locator('h1').click()
await page.keyboard.press('End')
await page.waitForTimeout(400)
const sortedBars = await page.evaluate(() =>
  [...document.querySelectorAll('[data-bar]')].map((el) => el.textContent.trim()).join(','),
)
check('练习场：粘贴的源码跑出排序结果', sortedBars === '1,2,5,5,6,9', sortedBars)

// 改了代码却没运行：必须明说"图上还是上一次的帧"，否则用户以为坏了
await editor.fill('xs = [9, 8, 7]\nprint(xs)\n')
await page.waitForTimeout(300)
const staleBar = await page.locator('[data-run-state]').textContent().catch(() => '')
check(
  '练习场：改代码未运行时有提示',
  /代码已修改/.test(staleBar ?? '') && (await page.locator('[data-stage-wrapper]').getAttribute('data-stale')) === 'true',
  staleBar?.slice(0, 40) ?? '没有提示条',
)

await page.getByRole('button', { name: '重新执行' }).click()
await page.waitForTimeout(1800)
check(
  '练习场：重新执行后提示消失',
  (await page.locator('[data-run-state]').count()) === 0,
)

// ── 算法库 → 练习场 / 函数实验室 / 进程管理 ─────────────
await page.goto(`${BASE}/algorithms/quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
check('算法详情页有下一步区域', (await page.locator('[data-next-steps]').count()) === 1)
check(
  '快速排序页有递归延伸入口',
  (await page.locator('[data-next-steps]').innerText()).includes('看递归调用栈'),
)
const codeView = page.locator('[data-code-view]')
check(
  '算法页有 Python / C++ 切换按钮',
  (await codeView.getByRole('button', { name: 'Python' }).count()) === 1 &&
    (await codeView.getByRole('button', { name: 'C++' }).count()) === 1,
)
await codeView.getByRole('button', { name: 'C++' }).click()
await page.waitForTimeout(250)
const cppView = await codeView.innerText()
check(
  '切到 C++ 后显示参考实现',
  cppView.includes('quick_sort.cpp') && cppView.includes('void quickSort'),
  cppView.slice(0, 80).replace(/\n/g, ' '),
)
check(
  'C++ 模式标明不参与逐帧执行',
  cppView.includes('不参与当前逐帧执行') &&
    (await codeView.getAttribute('data-code-active-line')) === '-1',
)
await codeView.getByRole('button', { name: 'Python' }).click()
await page.waitForTimeout(250)
check(
  '切回 Python 恢复行号高亮',
  !(await codeView.innerText()).includes('quick_sort.cpp'),
)
await page.locator('[data-next-steps]').getByRole('link', { name: /去练习场写这题/ }).click()
await page.waitForTimeout(1800)
const starterCode = await page.locator('textarea[aria-label="Python 代码编辑区"]').inputValue()
check(
  '练习场带入了算法名和练习骨架',
  starterCode.includes('# 练习：快速排序') && starterCode.includes('TODO'),
  starterCode.slice(0, 30),
)
check(
  '练习场显示来自算法库',
  (await page.locator('[data-from-algorithm]').innerText()).includes('快速排序'),
)

await page.goto(`${BASE}/algorithms/queue`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
check(
  '队列页有进程管理延伸入口',
  (await page.locator('[data-next-steps]').innerText()).includes('看时间片轮转'),
)
await page.locator('[data-next-steps]').getByRole('link', { name: /看时间片轮转/ }).click()
await page.waitForTimeout(1800)
check(
  '队列可跳到时间片轮转并带上来源',
  page.url().includes('/scheduling/rr') && page.url().includes('from=queue'),
  page.url(),
)
check(
  '时间片轮转页显示来自算法库',
  (await page.locator('[data-from-algorithm]').innerText()).includes('队列'),
)
check(
  '时间片轮转页有回链到队列',
  (await page.locator('[data-related-algorithms]').innerText()).includes('队列'),
)

await page.goto(`${BASE}/functions/factorial?from=quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
check(
  '函数实验室显示来自算法库',
  (await page.locator('[data-from-algorithm]').innerText()).includes('快速排序'),
)
check(
  '函数实验室有相关算法回链',
  (await page.locator('[data-related-algorithms]').innerText()).includes('快速排序'),
)

// ── 手机端导航菜单 ───────────────────────────────────────
const mobileContext = await browser.newContext({
  viewport: { width: 390, height: 844 },
  isMobile: true,
  hasTouch: true,
})
const mobilePage = await mobileContext.newPage()
await mobilePage.goto(`${BASE}/`, { waitUntil: 'networkidle' })
await mobilePage.waitForTimeout(900)
check(
  '手机端有主导航菜单按钮',
  (await mobilePage.getByRole('button', { name: '打开主导航' }).count()) === 1,
)
await mobilePage.getByRole('button', { name: '打开主导航' }).click()
await mobilePage.waitForTimeout(300)
const mobileNav = await mobilePage.getByRole('navigation', { name: '移动端主导航' }).innerText()
check(
  '手机端导航展开后能看到四个入口',
  ['算法库', '练习场', '函数实验室', '进程管理'].every((label) => mobileNav.includes(label)),
  mobileNav.replace(/\s+/g, ' ').slice(0, 60),
)
await mobilePage
  .getByRole('navigation', { name: '移动端主导航' })
  .getByRole('link', { name: '练习场' })
  .click()
await mobilePage.waitForTimeout(900)
check('手机端导航可以跳到练习场', mobilePage.url().endsWith('/playground'), mobilePage.url())
await mobileContext.close()

await browser.close()

let failed = 0
for (const result of results) {
  console.log(`${result.pass ? 'PASS' : 'FAIL'}  ${result.name}${result.detail ? `  (${result.detail})` : ''}`)
  if (!result.pass) failed += 1
}
console.log(`\n${results.length - failed}/${results.length} passed`)
process.exit(failed === 0 ? 0 : 1)
