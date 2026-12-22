/** 重新生成答辩 PPT 用到的当前界面截图（学习路径、专题筛选、下一步、C++ 切换等）。 */
import { chromium } from 'playwright'
import { mkdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const OUT = join(HERE, '..', '..', 'docs', 'deck-assets')
const BASE = 'http://127.0.0.1:8000'

mkdirSync(OUT, { recursive: true })

const browser = await chromium.launch({ channel: 'chrome' })
const ctx = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  deviceScaleFactor: 2,
})
const page = await ctx.newPage()

await page.goto(`${BASE}/`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1300)
await page.locator('#learning-path').screenshot({ path: join(OUT, 'home-learning.png') })

await page.goto(`${BASE}/algorithms?category=graphs`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1000)
await page.screenshot({ path: join(OUT, 'catalog-graphs.png') })
await page.locator('[data-subcategory-filter]').getByRole('button', { name: /最短路径/ }).click()
await page.waitForTimeout(500)
await page.screenshot({ path: join(OUT, 'catalog-shortest-path.png') })

await page.goto(`${BASE}/algorithms/quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
await page.locator('body').click({ position: { x: 700, y: 200 } })
for (let i = 0; i < 5; i += 1) {
  await page.keyboard.press('ArrowRight')
  await page.waitForTimeout(70)
}
await page.waitForTimeout(400)
await page.locator('[data-work-area]').screenshot({ path: join(OUT, 'detail-workarea.png') })
await page.locator('[data-next-steps]').screenshot({ path: join(OUT, 'detail-next.png') })
await page.locator('[data-code-view]').getByRole('button', { name: 'C++' }).click()
await page.waitForTimeout(400)
await page.locator('[data-code-view]').screenshot({ path: join(OUT, 'detail-cpp.png') })

await page.goto(`${BASE}/playground?from=quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(2300)
await page.screenshot({ path: join(OUT, 'practice-from.png') })

await page.goto(`${BASE}/functions/factorial?from=quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
await page.screenshot({ path: join(OUT, 'functions-from.png') })

await page.goto(`${BASE}/scheduling/rr?from=queue`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1600)
await page.screenshot({ path: join(OUT, 'scheduling-from.png') })

await browser.close()
console.log('deck screenshots updated')
