import { chromium } from 'playwright'
import { mkdirSync } from 'node:fs'

const BASE = process.env.BASE ?? 'http://127.0.0.1:8000'
const OUT = 'shots'
mkdirSync(OUT, { recursive: true })

const browser = await chromium.launch({ channel: process.env.CHANNEL ?? 'chrome' })

async function shoot({ name, path, width, height, mobile = false, theme = 'light', fullPage = true, steps = 0 }) {
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 2,
    isMobile: mobile,
    hasTouch: mobile,
  })
  const page = await context.newPage()
  await page.goto(`${BASE}${path}`, { waitUntil: 'networkidle' })
  if (theme === 'dark') {
    await page.evaluate(() => localStorage.setItem('algolens-theme', 'dark'))
    await page.reload({ waitUntil: 'networkidle' })
  }
  await page.waitForTimeout(900)

  for (let i = 0; i < steps; i += 1) {
    await page.keyboard.press('ArrowRight')
    await page.waitForTimeout(90)
  }
  await page.waitForTimeout(500)

  await page.screenshot({ path: `${OUT}/${name}.png`, fullPage })
  await context.close()
}

await shoot({ name: 'home-light', path: '/', width: 1440, height: 960 })
await shoot({ name: 'catalog-light', path: '/algorithms', width: 1440, height: 960 })
await shoot({
  name: 'detail-light',
  path: '/algorithms/bubble-sort',
  width: 1440,
  height: 1000,
  steps: 5,
})
await shoot({
  name: 'detail-dark',
  path: '/algorithms/bubble-sort',
  width: 1440,
  height: 1000,
  theme: 'dark',
  steps: 5,
})
await shoot({
  name: 'detail-mobile',
  path: '/algorithms/bubble-sort',
  width: 390,
  height: 844,
  mobile: true,
  steps: 5,
})
await shoot({
  name: 'detail-selection',
  path: '/algorithms/selection-sort',
  width: 1440,
  height: 1000,
  steps: 1,
})
await shoot({
  name: 'detail-insertion',
  path: '/algorithms/insertion-sort',
  width: 1440,
  height: 1000,
  steps: 3,
})
await shoot({
  name: 'detail-quick',
  path: '/algorithms/quick-sort',
  width: 1440,
  height: 1000,
  steps: 26,
})
await shoot({
  name: 'detail-merge',
  path: '/algorithms/merge-sort',
  width: 1440,
  height: 1000,
  steps: 6,
})
await shoot({
  name: 'detail-binary',
  path: '/algorithms/binary-search',
  width: 1440,
  height: 1000,
  steps: 2,
})

await shoot({ name: 'detail-stack', path: '/algorithms/stack', width: 1440, height: 1000, steps: 3 })
await shoot({ name: 'detail-queue', path: '/algorithms/queue', width: 1440, height: 1000, steps: 6 })

await shoot({ name: 'detail-list', path: '/algorithms/linked-list', width: 1440, height: 1000, steps: 8 })
await shoot({ name: 'detail-bst', path: '/algorithms/bst', width: 1440, height: 1000, steps: 4 })
await shoot({ name: 'detail-heap', path: '/algorithms/heap', width: 1440, height: 1000, steps: 6 })

await shoot({ name: 'detail-bfs', path: '/algorithms/bfs', width: 1440, height: 1000, steps: 8 })
await shoot({ name: 'detail-dijkstra', path: '/algorithms/dijkstra', width: 1440, height: 1000, steps: 12 })

await shoot({ name: 'detail-prim', path: '/algorithms/prim', width: 1440, height: 1000, steps: 26 })
await shoot({ name: 'detail-kruskal', path: '/algorithms/kruskal', width: 1440, height: 1000, steps: 30 })

await shoot({ name: 'analysis-perf', path: '/algorithms/performance-comparison', width: 1440, height: 1100, steps: 0 })
await shoot({ name: 'analysis-time', path: '/algorithms/time-complexity', width: 1440, height: 1100, steps: 0 })

await shoot({ name: 'functions-home', path: '/functions', width: 1440, height: 1000, steps: 0 })
await shoot({ name: 'functions-call', path: '/functions/call-stack', width: 1440, height: 1000, steps: 5 })
await shoot({ name: 'functions-nested', path: '/functions/nested-calls', width: 1440, height: 1000, steps: 10 })
await shoot({ name: 'functions-dark', path: '/functions/nested-calls', width: 1440, height: 1000, steps: 10, theme: 'dark' })

await shoot({ name: 'scheduling-compare', path: '/scheduling', width: 1440, height: 1400, steps: 0 })
await shoot({ name: 'scheduling-rr', path: '/scheduling/rr', width: 1440, height: 1050, steps: 7 })
await shoot({ name: 'scheduling-fcfs-dark', path: '/scheduling/fcfs', width: 1440, height: 1050, steps: 3, theme: 'dark' })

await shoot({ name: 'deadlock-classic', path: '/deadlock/classic', width: 1440, height: 1150, steps: 5 })
await shoot({ name: 'deadlock-ordered', path: '/deadlock/ordered', width: 1440, height: 1150, steps: 6 })
await shoot({ name: 'deadlock-dark', path: '/deadlock/classic', width: 1440, height: 1150, steps: 5, theme: 'dark' })

await browser.close()
console.log('screenshots written to', OUT)
