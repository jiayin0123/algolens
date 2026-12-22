import { chromium } from 'playwright'

/**
 * 程序化视觉审计。
 *
 * 截图需要人眼看，但"有没有横向溢出""对比度够不够""图例是不是真的有 5 条线"
 * 这类问题可以用 DOM 量出来，而且比肉眼更可靠、能进回归。
 *
 * 用法：node scripts/audit.mjs
 */

const BASE = process.env.BASE ?? 'http://127.0.0.1:8000'

const PAGES = [
  { path: '/', name: '首页' },
  { path: '/algorithms', name: '算法库' },
  { path: '/algorithms/bubble-sort', name: '冒泡' },
  { path: '/algorithms/selection-sort', name: '选择' },
  { path: '/algorithms/insertion-sort', name: '插入' },
  { path: '/algorithms/quick-sort', name: '快排' },
  { path: '/algorithms/merge-sort', name: '归并' },
  { path: '/algorithms/binary-search', name: '二分' },
  { path: '/algorithms/stack', name: '栈' },
  { path: '/algorithms/queue', name: '队列' },
  { path: '/algorithms/linked-list', name: '链表' },
  { path: '/algorithms/bst', name: 'BST' },
  { path: '/algorithms/red-black-tree', name: '红黑树' },
  { path: '/algorithms/heap', name: '堆' },
  { path: '/algorithms/bfs', name: 'BFS' },
  { path: '/algorithms/dijkstra', name: 'Dijkstra' },
  { path: '/algorithms/prim', name: 'Prim' },
  { path: '/algorithms/kruskal', name: 'Kruskal' },
  { path: '/algorithms/knapsack', name: '背包' },
  { path: '/algorithms/lcs', name: 'LCS' },
  { path: '/algorithms/edit-distance', name: '编辑距离' },
  { path: '/algorithms/lis', name: 'LIS' },
  { path: '/algorithms/matrix-chain', name: '矩阵连乘' },
  { path: '/algorithms/longest-palindrome', name: '最长回文子串' },
  { path: '/algorithms/kmp', name: 'KMP' },
  { path: '/algorithms/rabin-karp', name: 'Rabin-Karp' },
  { path: '/algorithms/manacher', name: 'Manacher' },
  { path: '/algorithms/permutations', name: '全排列' },
  { path: '/algorithms/n-queens', name: 'N 皇后' },
  { path: '/algorithms/combination-sum', name: '组合总和' },
  { path: '/algorithms/activity-selection', name: '活动选择' },
  { path: '/algorithms/huffman', name: '霍夫曼' },
  { path: '/algorithms/hash-table', name: '哈希表' },
  { path: '/algorithms/avl-tree', name: 'AVL' },
  { path: '/algorithms/trie', name: 'Trie' },
  { path: '/algorithms/segment-tree', name: '线段树' },
  { path: '/algorithms/fenwick-tree', name: '树状数组' },
  { path: '/algorithms/union-find', name: '并查集' },
  { path: '/algorithms/floyd-warshall', name: 'Floyd' },
  { path: '/algorithms/tarjan-scc', name: 'Tarjan' },
  { path: '/algorithms/max-flow', name: '最大流' },
  { path: '/algorithms/a-star', name: 'A*' },
  { path: '/algorithms/bipartite-matching', name: '二分图匹配' },
  { path: '/algorithms/islands', name: '岛屿数量' },
  { path: '/algorithms/sliding-window-max', name: '滑动窗口最大值' },
  { path: '/algorithms/longest-unique-substring', name: '最长无重复子串' },
  { path: '/algorithms/max-subarray', name: '最大子数组和' },
  { path: '/algorithms/climbing-stairs', name: '爬楼梯' },
  { path: '/algorithms/house-robber', name: '打家劫舍' },
  { path: '/algorithms/coin-change', name: '零钱兑换' },
  { path: '/algorithms/unique-paths', name: '不同路径' },
  { path: '/algorithms/subsets', name: '子集' },
  { path: '/algorithms/generate-parentheses', name: '括号生成' },
  { path: '/algorithms/lru-cache', name: 'LRU 缓存' },
  { path: '/algorithms/time-complexity', name: '时间复杂度' },
  { path: '/algorithms/performance-comparison', name: '性能对比' },
  { path: '/functions', name: '函数实验室' },
  { path: '/functions/call-stack', name: '函数调用' },
  { path: '/functions/nested-calls', name: '多层调用' },
  { path: '/scheduling', name: '调度对比' },
  { path: '/scheduling/rr', name: '时间片轮转' },
  { path: '/deadlock/classic', name: '死锁' },
  { path: '/deadlock/ordered', name: '统一加锁' },
  { path: '/playground', name: '自定义代码' },
]

const WIDTHS = [
  { width: 1440, height: 900, label: 'desktop' },
  { width: 1024, height: 800, label: 'laptop' },
  { width: 768, height: 900, label: 'tablet' },
  { width: 390, height: 844, label: 'mobile' },
]

const results = []
const check = (name, pass, detail = '') => results.push({ name, pass, detail })

const browser = await chromium.launch({ channel: 'chrome' })

// ── 1. 布局：四档宽度下都不能横向溢出 ────────────────────
for (const page of PAGES) {
  for (const viewport of WIDTHS) {
    const context = await browser.newContext({
      viewport: { width: viewport.width, height: viewport.height },
      isMobile: viewport.width < 500,
      hasTouch: viewport.width < 500,
    })
    const p = await context.newPage()
    await p.goto(`${BASE}${page.path}`, { waitUntil: 'networkidle' })
    await p.waitForTimeout(500)

    const overflow = await p.evaluate(() => {
      const doc = document.documentElement
      return {
        scrollWidth: doc.scrollWidth,
        innerWidth: window.innerWidth,
        // 找出真正造成溢出的元素，方便定位
        culprits: [...document.querySelectorAll('*')]
          .filter((el) => {
            const rect = el.getBoundingClientRect()
            return rect.right > window.innerWidth + 2 && rect.width > 0
          })
          .slice(0, 3)
          .map((el) => `${el.tagName.toLowerCase()}.${String(el.className).slice(0, 40)}`)
      }
    })

    check(
      `${page.name} · ${viewport.label} 无横向溢出`,
      overflow.scrollWidth <= overflow.innerWidth + 1,
      overflow.culprits.length ? `溢出元素：${overflow.culprits.join(' | ')}` : '',
    )

    await context.close()
  }
}

// ── 2. 对比度（两套主题）────────────────────────────────
const CONTRAST_SAMPLES = [
  { path: '/algorithms/bubble-sort', label: '详情页' },
  { path: '/algorithms', label: '算法库' },
  { path: '/', label: '首页' },
  { path: '/functions', label: '函数实验室' },
  { path: '/functions/call-stack', label: '函数调用' },
  { path: '/scheduling', label: '调度对比' },
  { path: '/deadlock/classic', label: '死锁' },
]

function contrastScript() {
  const toRgb = (value) => {
    const match = value.match(/rgba?\(([^)]+)\)/)
    if (!match) return null
    const parts = match[1].split(',').map((n) => parseFloat(n.trim()))
    return { r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1 }
  }

  const luminance = ({ r, g, b }) => {
    const channel = (v) => {
      const s = v / 255
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4)
    }
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)
  }

  // 往上找到第一个不透明的背景
  const effectiveBackground = (el) => {
    let node = el
    while (node && node !== document.documentElement) {
      const bg = toRgb(getComputedStyle(node).backgroundColor)
      if (bg && bg.a > 0.85) return bg
      node = node.parentElement
    }
    const root = toRgb(getComputedStyle(document.documentElement).backgroundColor)
    return root ?? { r: 251, g: 250, b: 248, a: 1 }
  }

  const ratio = (fg, bg) => {
    const l1 = luminance(fg)
    const l2 = luminance(bg)
    const light = Math.max(l1, l2)
    const dark = Math.min(l1, l2)
    return (light + 0.05) / (dark + 0.05)
  }

  const samples = []
  for (const el of document.querySelectorAll('p, h1, h2, h3, span, dt, dd, a, button')) {
    const text = (el.textContent ?? '').trim()
    if (!text || text.length > 60) continue
    if (el.children.length > 0) continue

    const style = getComputedStyle(el)
    if (style.visibility === 'hidden' || style.display === 'none') continue
    if (parseFloat(style.opacity) < 0.5) continue

    const rect = el.getBoundingClientRect()
    if (rect.width === 0 || rect.height === 0) continue

    const fg = toRgb(style.color)
    if (!fg || fg.a < 0.5) continue

    const size = parseFloat(style.fontSize)
    const weight = parseInt(style.fontWeight, 10) || 400
    // 大字号（≥18.66px 粗体 或 ≥24px）按 AA 大文本算 3:1
    const isLarge = size >= 24 || (size >= 18.66 && weight >= 700)
    const required = isLarge ? 3 : 4.5

    samples.push({
      text: text.slice(0, 24),
      ratio: Math.round(ratio(fg, effectiveBackground(el)) * 100) / 100,
      required,
      size,
    })
  }
  return samples
}

for (const theme of ['light', 'dark']) {
  for (const page of CONTRAST_SAMPLES) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
    const p = await context.newPage()
    await p.goto(`${BASE}${page.path}`, { waitUntil: 'networkidle' })
    if (theme === 'dark') {
      await p.evaluate(() => localStorage.setItem('algolens-theme', 'dark'))
      await p.reload({ waitUntil: 'networkidle' })
    }
    await p.waitForTimeout(600)

    // 只审第 1 步会漏掉 compare / swap / select 这些中途状态的颜色，
    // 所以沿时间线抽几个点分别取样再合并
    const allSamples = []
    const stops = page.path.includes('/algorithms/') && page.path.split('/').length > 3
      ? [0, 3, 8, 20]
      : [0]

    for (const stop of stops) {
      if (stop > 0) {
        await p.locator('body').click({ position: { x: 5, y: 400 } })
        for (let i = 0; i < stop; i += 1) {
          await p.keyboard.press('ArrowRight')
        }
        await p.waitForTimeout(320)
      }
      const samples = await p.evaluate(contrastScript)
      allSamples.push(...samples)
    }

    const failures = allSamples.filter((s) => s.ratio < s.required - 0.05)
    const worst = allSamples.reduce(
      (min, s) => (s.ratio / s.required < min.ratio / min.required ? s : min),
      allSamples[0] ?? { ratio: 99, required: 1, text: '-' },
    )

    check(
      `${page.label} · ${theme} 对比度达标`,
      failures.length === 0,
      failures.length
        ? `${failures.length} 处不达标，最差「${failures[0].text}」${failures[0].ratio}:1 < ${failures[0].required}`
        : `${allSamples.length} 个样本，最低 ${worst.ratio}:1（要求 ${worst.required}）`,
    )
    await context.close()
  }
}

// ── 3. 复杂度曲线图确实画对了 ───────────────────────────
{
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const p = await context.newPage()
  await p.goto(`${BASE}/algorithms/quick-sort`, { waitUntil: 'networkidle' })
  await p.waitForTimeout(600)

  const chart = await p.evaluate(() => {
    const svg = document.querySelector('svg[role="img"][aria-label*="复杂度"]')
    if (!svg) return null
    const paths = [...svg.querySelectorAll('path')]
    return {
      pathCount: paths.length,
      widths: paths.map((el) => parseFloat(el.getAttribute('stroke-width') ?? '0')),
      opacities: paths.map((el) => parseFloat(el.getAttribute('stroke-opacity') ?? '1')),
      label: svg.getAttribute('aria-label'),
      box: svg.getBoundingClientRect().toJSON(),
    }
  })

  check('复杂度图存在', chart !== null)
  if (chart) {
    check('复杂度图画了 5 条曲线', chart.pathCount === 5, `${chart.pathCount} 条`)
    check(
      '当前算法的曲线被加粗',
      chart.widths.filter((w) => w >= 2).length === 1,
      `加粗 ${chart.widths.filter((w) => w >= 2).length} 条`,
    )
    check(
      '其余曲线被压暗',
      chart.opacities.filter((o) => o < 0.5).length === 4,
      `${chart.opacities.filter((o) => o < 0.5).length} 条半透明`,
    )
    check('快排高亮的是 n log n', chart.label?.includes('n log n') ?? false, chart.label ?? '')
    check(
      '图表尺寸正常',
      chart.box.width > 200 && chart.box.height > 100,
      `${Math.round(chart.box.width)}×${Math.round(chart.box.height)}`,
    )
  }
  await context.close()
}

// ── 4. 舞台必须占据主要宽度 ─────────────────────────────
// 这条是防回归的：曾经舞台只有 648px，两边大片空白，用户明确抱怨过。
{
  for (const viewport of [
    { width: 1440, label: '1440' },
    { width: 1750, label: '1750' },
  ]) {
    const context = await browser.newContext({
      viewport: { width: viewport.width, height: 1000 },
    })
    const p = await context.newPage()
    await p.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })
    await p.waitForTimeout(600)

    const metrics = await p.evaluate(() => {
      const main = document.querySelector('main')
      const bar = document.querySelector('[data-bar]')
      const stage = bar?.closest('.overflow-hidden')
      const plot = bar?.parentElement
      const rect = (el) => (el ? el.getBoundingClientRect() : null)
      return {
        mainWidth: rect(main)?.width ?? 0,
        stageWidth: rect(stage)?.width ?? 0,
        plotWidth: rect(plot)?.width ?? 0,
      }
    })

    const stageRatio = metrics.stageWidth / metrics.mainWidth
    const plotRatio = metrics.plotWidth / metrics.stageWidth

    check(
      `${viewport.label} 舞台占内容宽度 ≥ 60%`,
      stageRatio >= 0.6,
      `${Math.round(metrics.stageWidth)} / ${Math.round(metrics.mainWidth)} = ${Math.round(stageRatio * 100)}%`,
    )
    check(
      `${viewport.label} 绘图区填满舞台 ≥ 90%`,
      plotRatio >= 0.9,
      `${Math.round(metrics.plotWidth)} / ${Math.round(metrics.stageWidth)} = ${Math.round(plotRatio * 100)}%`,
    )
    await context.close()
  }
}

// ── 4b. 图布局必须确定 + 节点不能重叠 ────────────────────
{
  const readPositions = async (p) =>
    p.evaluate(() =>
      [...document.querySelectorAll('[data-graph-node]')].map((el) => {
        const box = el.getBoundingClientRect()
        return {
          x: Math.round(box.x + box.width / 2),
          y: Math.round(box.y + box.height / 2),
          w: Math.round(box.width),
        }
      }),
    )

  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
  const p = await context.newPage()

  const positions = []
  for (let run = 0; run < 3; run += 1) {
    await p.goto(`${BASE}/algorithms/bfs`, { waitUntil: 'networkidle' })
    await p.waitForTimeout(900)
    positions.push(await readPositions(p))
  }

  // 三次刷新必须给出完全一样的坐标——否则学生无法跟踪节点
  const first = JSON.stringify(positions[0])
  check(
    '图布局确定性（刷新 3 次坐标不变）',
    positions.every((pos) => JSON.stringify(pos) === first),
    `${positions[0].length} 个节点`,
  )

  // 任意两个节点的圆心距离必须大于节点直径，否则看起来是重叠的一团
  const nodes = positions[0]
  let minGap = Infinity
  for (let i = 0; i < nodes.length; i += 1) {
    for (let j = i + 1; j < nodes.length; j += 1) {
      const gap = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y)
      minGap = Math.min(minGap, gap)
    }
  }
  const diameter = nodes[0]?.w ?? 0
  check(
    '图节点不重叠',
    minGap > diameter * 1.1,
    `最近两个节点间距 ${Math.round(minGap)}px，节点直径 ${diameter}px`,
  )

  await context.close()
}

// ── 4c. 两栏等高 + 代码面板要够高 ────────────────────────
// 这两条也是防回归：曾经右栏比左栏矮 140–300px，代码只能看到 320px。
{
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
  const p = await context.newPage()

  for (const slug of ['bubble-sort', 'heap', 'dijkstra']) {
    await p.goto(`${BASE}/algorithms/${slug}`, { waitUntil: 'networkidle' })
    await p.waitForTimeout(800)

    const m = await p.evaluate(() => {
      const grid = document.querySelector('main > div.grid')
      const left = grid?.children[0]
      const right = grid?.children[1]
      // 代码面板不再固定是右栏第一个子元素（解说在上面），直接整列找选择器
      const scroller = right?.querySelector('.overflow-auto')
      const h = (el) => (el ? Math.round(el.getBoundingClientRect().height) : 0)
      // 舞台底部 与 解说面板底部，都必须落在视口内
      const stage = left?.children[0]?.getBoundingClientRect()
      let stepRect = null
      for (const el of right?.children ?? []) {
        if (/^第 \d+ 步/.test(el.innerText ?? '')) stepRect = el.getBoundingClientRect()
      }
      const vh = window.innerHeight
      return {
        left: h(left),
        right: h(right),
        visible: scroller ? Math.round(scroller.clientHeight) : 0,
        stageBottom: stage ? Math.round(stage.bottom) : null,
        stepBottom: stepRect ? Math.round(stepRect.bottom) : null,
        vh,
        bothVisible: Boolean(stage && stepRect && stage.bottom <= vh && stepRect.bottom <= vh),
      }
    })

    // 真正要守的是"舞台和解说同屏"：
    // 两栏等高是旧布局的产物，现在左栏装舞台、右栏装解说+代码，本就不该等高。
    check(
      `${slug} 舞台与解说同屏`,
      m.bothVisible === true,
      `舞台底 ${m.stageBottom} / 解说底 ${m.stepBottom} / 视口 ${m.vh}`,
    )

    // 代码可视区至少 420px（约 16 行），比原来的 320 明显更多
    check(
      `${slug} 代码面板可读高度 ≥ 420px`,
      m.visible >= 420,
      `可视 ${m.visible}px`,
    )
  }

  await context.close()
}

// ── 4.5 自定义代码区：光标对得上、图画得下 ────────────────
{
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const p = await context.newPage()
  await p.goto(`${BASE}/playground`, { waitUntil: 'networkidle' })
  await p.waitForTimeout(1200)

  // 输入层是透明的 textarea，盖在语法色图层上。两层的左边界差多少，
  // 光标就偏离字符多少——差 12px 时看起来就是"光标落在字符上"。
  const align = await p.evaluate(() => {
    const textarea = document.querySelector('textarea[aria-label="Python 代码编辑区"]')
    const row = textarea.parentElement.querySelector('[data-code-line="1"]')
    const code = row.querySelector('code')
    return {
      pad: parseFloat(getComputedStyle(textarea).paddingLeft),
      codeStart: code.getBoundingClientRect().left - row.getBoundingClientRect().left,
    }
  })
  check(
    '自定义代码区：光标与字符对齐',
    Math.abs(align.pad - align.codeStart) <= 1,
    `内边距 ${align.pad} / 代码起点 ${align.codeStart}`,
  )

  // 切到带图的示例
  await p.getByRole('button', { name: '图的遍历' }).click()
  await p.waitForTimeout(2200)

  const graph = await p.evaluate(() => {
    const card = document.querySelector('[data-playground-stage] > div')
    const svg = card?.querySelector('svg')
    if (!card || !svg) return null
    const cardRect = card.getBoundingClientRect()
    const svgRect = svg.getBoundingClientRect()
    const nodes = [...card.querySelectorAll('[data-graph-node] circle')].map((el) =>
      el.getBoundingClientRect(),
    )
    const outside = nodes.filter(
      (node) =>
        node.top < cardRect.top - 1 ||
        node.bottom > cardRect.bottom + 1 ||
        node.left < cardRect.left - 1 ||
        node.right > cardRect.right + 1,
    )
    // 边长按 viewBox → 屏幕的缩放换算，量的是屏幕上真实的边
    const scale = svgRect.width / svg.viewBox.baseVal.width
    const edges = [...svg.querySelectorAll('line')].map(
      (line) =>
        Math.hypot(
          line.x2.baseVal.value - line.x1.baseVal.value,
          line.y2.baseVal.value - line.y1.baseVal.value,
        ) * scale,
    )
    return {
      cards: Math.round(cardRect.width),
      svgWidth: Math.round(svgRect.width),
      svgHeight: Math.round(svgRect.height),
      cardHeight: Math.round(cardRect.height),
      nodes: nodes.length,
      outside: outside.length,
      longestEdge: Math.round(Math.max(...edges, 0)),
    }
  })

  check(
    '自定义代码区：图的节点完整落在卡片里',
    graph !== null && graph.outside === 0,
    graph ? `节点 ${graph.nodes} / 越界 ${graph.outside}` : '没有找到图',
  )
  check(
    '自定义代码区：图不撑满舞台宽度',
    graph !== null && graph.svgWidth <= graph.cards * 0.85,
    graph ? `图 ${graph.svgWidth} / 卡片 ${graph.cards}` : '',
  )
  check(
    '自定义代码区：边长不超过卡片宽度的三分之一',
    graph !== null && graph.longestEdge <= graph.cards / 3,
    graph ? `最长边 ${graph.longestEdge} / 卡片 ${graph.cards}` : '',
  )

  // 卫星卡：并列的队列 / 集合不能把左栏撑破
  await p.locator('h1').click()
  await p.keyboard.press('End')
  await p.waitForTimeout(300)
  const satellites = await p.evaluate(() => {
    const cards = [...document.querySelectorAll('[data-satellite]')]
    const column = document.querySelector('[data-work-area] > div')
    return {
      count: cards.length,
      overflow: column ? column.scrollWidth - column.clientWidth : 0,
      names: cards.map((card) => card.getAttribute('data-satellite')),
    }
  })
  check(
    '自定义代码区：卫星卡并列且不撑破左栏',
    satellites.count >= 2 && satellites.overflow <= 1,
    `${satellites.names.join(' / ')} · 溢出 ${satellites.overflow}px`,
  )

  await context.close()
}

// ── 5. 双主题真的换了颜色 ──────────────────────────────
{
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const p = await context.newPage()
  await p.goto(`${BASE}/algorithms/bubble-sort`, { waitUntil: 'networkidle' })

  const read = () =>
    p.evaluate(() => {
      const style = getComputedStyle(document.documentElement)
      return {
        canvas: style.getPropertyValue('--canvas').trim(),
        text: style.getPropertyValue('--text').trim(),
        theme: document.documentElement.dataset.theme,
      }
    })

  const light = await read()
  await p.getByRole('button', { name: /亮色主题/ }).click()
  await p.waitForTimeout(400)
  const dark = await read()

  check('主题切换改变了画布色', light.canvas !== dark.canvas, `${light.canvas} → ${dark.canvas}`)
  check('主题切换改变了文字色', light.text !== dark.text, `${light.text} → ${dark.text}`)
  check('主题属性正确', dark.theme === 'dark', dark.theme)
  await context.close()
}

await browser.close()

let failed = 0
for (const result of results) {
  if (!result.pass) failed += 1
  console.log(
    `${result.pass ? 'PASS' : 'FAIL'}  ${result.name}${result.detail ? `  (${result.detail})` : ''}`,
  )
}
console.log(`\n${results.length - failed}/${results.length} passed`)
process.exit(failed === 0 ? 0 : 1)
