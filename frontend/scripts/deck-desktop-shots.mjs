/** 桌面底稿修改版所需的真实界面截图。 */
import { chromium } from 'playwright'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const OUT = join(HERE, '..', '..', 'docs', 'deck-assets')
const BASE = 'http://127.0.0.1:8000'

const browser = await chromium.launch({ channel: 'chrome' })
const context = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  deviceScaleFactor: 2,
})
const page = await context.newPage()

await page.goto(`${BASE}/algorithms`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1200)
await page.screenshot({ path: join(OUT, 'catalog-home.png') })

await page.goto(`${BASE}/algorithms/quick-sort`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
await page.locator('[data-code-view]').getByRole('button', { name: 'C++' }).click()
await page.waitForTimeout(300)
await page.locator('[data-code-view]').screenshot({ path: join(OUT, 'detail-cpp.png') })

await page.goto(`${BASE}/#learning-path`, { waitUntil: 'networkidle' })
await page.waitForTimeout(1000)
await page.locator('#learning-path').screenshot({ path: join(OUT, 'home-learning.png') })

await browser.close()
console.log('desktop deck screenshots updated')
