/**
 * 为答辩 PPT 采集元素级截图：代码面板、播放条、注解面板、六种可视化形态。
 *
 * 放在 frontend/scripts 下是因为 playwright 装在 frontend/node_modules。
 * 元素选择器依赖详情页的固定结构：左栏 = 舞台/筛选条/播放条，
 * 右栏 = 注解面板/代码面板，所以用 children 下标定位，采集后打印尺寸校验。
 */
import { chromium } from 'playwright'
import { mkdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const OUT = join(HERE, '..', '..', 'docs', 'deck-assets')
const BASE = 'http://127.0.0.1:8000'

const SHAPES = [
  ['bubble-sort', 'shape-array.png'],
  ['stack', 'shape-stack.png'],
  ['queue', 'shape-queue.png'],
  ['linked-list', 'shape-linked.png'],
  ['bst', 'shape-tree.png'],
  ['dijkstra', 'shape-graph.png'],
]

// 右栏第 2 个是代码面板、第 1 个是注解；左栏第 3 个是播放条
const CLOSEUPS = [
  ['panel-code.png', 2, 2],
  ['panel-step.png', 2, 1],
  ['panel-playback.png', 1, 3],
]

const AT = (page, column, index) =>
  page
    .locator(`[data-work-area] > div:nth-child(${column})`)
    .locator(`:scope > *:nth-child(${index})`)

mkdirSync(OUT, { recursive: true })

const browser = await chromium.launch({ channel: 'chrome' })
const ctx = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  deviceScaleFactor: 2,
})
const page = await ctx.newPage()
const sizes = {}

await page.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
await page.locator('body').click({ position: { x: 700, y: 200 } })
for (let i = 0; i < 6; i += 1) {
  await page.keyboard.press('ArrowRight')
  await page.waitForTimeout(60)
}
await page.waitForTimeout(400)
await page.screenshot({ path: join(OUT, 'detail-full.png') })

// 记录四个关键区域在整页截图里的相对位置，供 PPT 精确打标注点
const regions = {}
const REGION_TARGETS = [
  ['stage', 1, 1],
  ['playback', 1, 3],
  ['step', 2, 1],
  ['code', 2, 2],
]
for (const [key, column, index] of REGION_TARGETS) {
  const box = await AT(page, column, index).boundingBox()
  if (box) regions[key] = [box.x, box.y, box.width, box.height].map((n) => Math.round(n))
}
const scrollY = await page.evaluate(() => window.scrollY)
const viewport = page.viewportSize()

writeFileSync(
  join(OUT, 'layout.json'),
  JSON.stringify({ viewport, scale: 2, scrollY, regions }, null, 1),
)

for (const [name, column, index] of CLOSEUPS) {
  const target = AT(page, column, index)
  if ((await target.count()) === 0) {
    console.log(`跳过 ${name}（选择器没命中）`)
    continue
  }
  await target.screenshot({ path: join(OUT, name) })
  const box = await target.boundingBox()
  sizes[name] = box ? [Math.round(box.width), Math.round(box.height)] : [0, 0]
}

for (const [slug, name] of SHAPES) {
  await page.goto(`${BASE}/algorithms/${slug}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(1300)
  await page.locator('body').click({ position: { x: 700, y: 200 } })
  await page.keyboard.press('ArrowRight')
  await page.waitForTimeout(150)
  await page.keyboard.press('ArrowRight')
  await page.waitForTimeout(500)
  const stage = AT(page, 1, 1)
  await stage.screenshot({ path: join(OUT, name) })
  const box = await stage.boundingBox()
  sizes[name] = box ? [Math.round(box.width), Math.round(box.height)] : [0, 0]
}

// 红黑树：第 9 页复杂算法案例（停在第 33 步，正好有一次重染色）
await page.goto(`${BASE}/algorithms/red-black-tree?step=32`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
const rbStage = AT(page, 1, 1)
await rbStage.screenshot({ path: join(OUT, 'red-black.png') })
const rbBox = await rbStage.boundingBox()
sizes['red-black.png'] = rbBox ? [Math.round(rbBox.width), Math.round(rbBox.height)] : [0, 0]

// 自定义代码区：主舞台 + 卫星卡 + 编辑器（第 11 页用）
const BFS = `from collections import deque
adj = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"], "E": []}
q, seen = deque(["A"]), set()
while q:
    node = q.popleft()
    if node in seen:
        continue
    seen.add(node)
    q.extend(adj[node])
print(sorted(seen))
`
await page.goto(`${BASE}/playground`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
await page.locator('textarea[aria-label="Python 代码编辑区"]').fill(BFS)
await page.getByRole('button', { name: '运行', exact: true }).click()
await page.waitForTimeout(2200)
await page.locator('h1').click()
for (let i = 0; i < 14; i += 1) {
  await page.keyboard.press('ArrowRight')
  await page.waitForTimeout(50)
}
await page.waitForTimeout(500)
const playground = page.locator('[data-work-area]')
await playground.screenshot({ path: join(OUT, 'playground.png') })
const playgroundBox = await playground.boundingBox()
sizes['playground.png'] = playgroundBox
  ? [Math.round(playgroundBox.width), Math.round(playgroundBox.height)]
  : [0, 0]

await browser.close()
console.log(JSON.stringify(sizes, null, 1))
