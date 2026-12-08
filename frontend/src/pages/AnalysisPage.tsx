import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { BenchmarkLab } from '../features/analysis/BenchmarkLab'
import { GrowthChart, type Series } from '../features/analysis/GrowthChart'
import { CATALOG } from '../features/algorithms/catalog'

/** 理论曲线：给定函数，算出几个规模上的操作数 */
function curve(
  label: string,
  tone: string,
  fn: (n: number) => number,
  sizes = [4, 8, 16, 32, 64, 128, 256],
  dashed = false,
): Series {
  return {
    label,
    tone,
    dashed,
    points: sizes.map((n) => ({ n, value: fn(n) })),
  }
}

const GROWTH_CURVES: Series[] = [
  curve('O(1)', 'var(--viz-sorted)', () => 1),
  curve('O(log n)', 'var(--viz-visited)', (n) => Math.log2(n) + 1),
  curve('O(n)', 'var(--viz-compare)', (n) => n),
  curve('O(n log n)', 'var(--accent)', (n) => n * (Math.log2(n) + 1)),
  curve('O(n²)', 'var(--viz-swap)', (n) => n * n),
]

/** 空间复杂度对照：按"额外占用"分类，比抽象的 O(1)/O(n) 更好理解 */
const SPACE_ROWS = [
  {
    name: '原地交换',
    space: 'O(1)',
    members: ['冒泡排序', '选择排序', '插入排序'],
    note: '只在原数组上交换，额外只用几个下标变量',
  },
  {
    name: '递归栈',
    space: 'O(log n)',
    members: ['快速排序'],
    note: '不额外开数组，但递归调用本身要占栈；最坏退化成 O(n)',
  },
  {
    name: '辅助数组',
    space: 'O(n)',
    members: ['归并排序'],
    note: '合并时需要一块和原数组等长的暂存区',
  },
  {
    name: '显式结构',
    space: 'O(V) / O(n)',
    members: ['栈', '队列', '链表', '二叉搜索树', '堆', '图算法'],
    note: '数据本身就要占这么多空间，与算法无关',
  },
]

const COMPLEXITY_NOTES = [
  {
    title: '大 O 描述的是增长，不是速度',
    body: 'O(n) 不代表"很快"，只代表"规模翻倍，工作量也翻倍"。一个 O(n²) 的算法在 n 很小时完全可能比 O(n log n) 跑得快——常数因子在小规模下更重要。',
  },
  {
    title: '双对数坐标下，幂函数变成直线',
    body: '取对数后 log(n^k) = k·log(n)，所以 n、n² 在对数坐标里是斜率 1 和 2 的直线。斜率本身就是增长阶——这是把复杂度"看出来"的最直接方式。',
  },
  {
    title: '对数为什么这么厉害',
    body: 'n 从 1 万涨到 100 万，只是 100 倍；但 log₂ n 只从 14 涨到 20。二分查找每翻一倍规模才多比较一次，这是它能在 100 万个元素里 20 步命中的原因。',
  },
  {
    title: '最好/最坏/平均是三件事',
    body: '插入排序在已排序输入上是 O(n)，逆序时是 O(n²)。说"插入排序是 O(n²)"只讲了最坏情况。看曲线形状时一定要问清楚：这是在什么输入上测的。',
  },
]

export function AnalysisPage({ slug }: { slug: string }) {
  if (slug === 'time-complexity') return <TimeComplexityView />
  if (slug === 'space-complexity') return <SpaceComplexityView />
  if (slug === 'performance-comparison') return <BenchmarkView />
  return <TimeComplexityView />
}

const TITLES: Record<string, { title: string; en: string }> = {
  'time-complexity': { title: '时间复杂度', en: 'Time Complexity' },
  'space-complexity': { title: '空间复杂度', en: 'Space Complexity' },
  'performance-comparison': { title: '性能对比', en: 'Benchmarks' },
}

function Shell({ slug, children }: { slug: string; children: React.ReactNode }) {
  const meta = TITLES[slug] ?? TITLES['time-complexity']
  return (
    <main className="container-page pb-24">
      <nav aria-label="面包屑" className="flex items-center gap-2 pt-8 text-body-sm text-ink-3">
        <Link to="/algorithms" className="transition-colors hover:text-ink">
          算法库
        </Link>
        <span aria-hidden>/</span>
        <span>算法分析</span>
        <span aria-hidden>/</span>
        <span className="text-ink-2">{meta.title}</span>
      </nav>

      <header className="mt-6 max-w-[54em]">
        <div className="flex flex-wrap items-baseline gap-3">
          <h1 className="text-display-2 text-ink">{meta.title}</h1>
          <span className="font-mono text-data text-ink-3">{meta.en}</span>
        </div>
      </header>

      <div className="mt-8 max-w-[1200px]">{children}</div>

      <section className="mt-16 max-w-[1200px] border-t border-line pt-12">
        <p className="text-label uppercase text-ink-3">继续</p>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <Link
            to="/algorithms"
            className="inline-flex items-center gap-2 rounded-sm border border-line bg-surface px-4 py-2 text-body-sm text-ink transition-colors hover:border-line-strong"
          >
            <ArrowLeft size={14} /> 返回算法库
          </Link>
          <span className="text-body-sm text-ink-3">
            已上线 {CATALOG.filter((item) => item.available).length} / {CATALOG.length} 个算法
          </span>
        </div>
      </section>
    </main>
  )
}

function TimeComplexityView() {
  return (
    <Shell slug="time-complexity">
      <p className="max-w-[36em] text-body-lg text-ink-2">
        时间复杂度描述的是"数据规模变大时，工作量按什么规律增长"。下面这张图把五种常见增长阶画在一起，
        纵轴是操作次数、横轴是数据规模，两个轴都取了对数。
      </p>

      <div className="mt-6">
        <GrowthChart
          series={GROWTH_CURVES}
          xLabel="数据规模 n"
          yLabel="操作次数"
          initialScale="log"
        />
      </div>

      <div className="mt-12 grid gap-8 lg:grid-cols-2">
        {COMPLEXITY_NOTES.map((note) => (
          <div key={note.title}>
            <h2 className="text-h3 text-ink">{note.title}</h2>
            <p className="mt-2 text-body text-ink-2">{note.body}</p>
          </div>
        ))}
      </div>

      <div className="mt-12">
        <h2 className="text-h2 text-ink">实际跑一遍</h2>
        <p className="mt-2 max-w-[38em] text-body text-ink-2">
          理论曲线是画出来的。下面这张是**真实执行**的结果：后端真的跑了排序，
          数了每一次比较和交换。
        </p>
        <div className="mt-5">
          <BenchmarkLab />
        </div>
      </div>
    </Shell>
  )
}

function SpaceComplexityView() {
  return (
    <Shell slug="space-complexity">
      <p className="max-w-[36em] text-body-lg text-ink-2">
        空间复杂度看的是"算法额外占了多少内存"，不包含输入本身。
        所以原地排序是 O(1)——它只在原数组上交换，额外只用几个下标变量。
      </p>

      <div className="mt-8 space-y-3">
        {SPACE_ROWS.map((row) => (
          <div
            key={row.name}
            className="grid gap-3 rounded-md border border-line bg-surface px-4 py-3.5 md:grid-cols-[140px_100px_1fr]"
          >
            <div className="flex items-center gap-2">
              <span className="text-body-sm font-medium text-ink">{row.name}</span>
            </div>
            <div className="font-mono text-data text-accent">{row.space}</div>
            <div>
              <p className="text-body-sm text-ink-2">{row.note}</p>
              <p className="mt-1.5 flex flex-wrap gap-1.5">
                {row.members.map((member) => (
                  <span
                    key={member}
                    className="rounded-full bg-canvas-subtle px-2 py-0.5 text-[11px] text-ink-3"
                  >
                    {member}
                  </span>
                ))}
              </p>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-12 rounded-md border border-line bg-surface-sunken p-5">
        <h2 className="text-h3 text-ink">一个常被忽略的事实</h2>
        <p className="mt-2 max-w-[42em] text-body text-ink-2">
          递归的代价不在数组上，而在**调用栈**上。快速排序看起来是"原地"的，
          但它每递归一层就要压一次栈。平均 log n 层，最坏（每次都选到最大元素作基准）会到 n 层——
          这时它不仅慢成 O(n²)，还可能把栈撑爆。
        </p>
        <p className="mt-3 max-w-[42em] text-body text-ink-2">
          所以"空间 O(1)"和"不额外开数组"是两件事。归并排序开了辅助数组，是明确的 O(n)；
          快速排序没开数组，但栈的开销是隐性的。
        </p>
      </div>
    </Shell>
  )
}

function BenchmarkView() {
  return (
    <Shell slug="performance-comparison">
      <p className="max-w-[36em] text-body-lg text-ink-2">
        把不同的排序算法放在同一组输入上跑，看操作次数差多少。
        所有数字都来自后端的真实执行——不是查表，也不是预先算好的。
      </p>

      <div className="mt-6">
        <BenchmarkLab />
      </div>

      <div className="mt-12 grid gap-8 lg:grid-cols-2">
        <div>
          <h2 className="text-h3 text-ink">为什么用操作次数而不是耗时</h2>
          <p className="mt-2 text-body text-ink-2">
            同一段代码在这台机器上跑 10ms，换一台可能 4ms。如果曲线随机器变形，
            那它讲的就不是算法复杂度，而是硬件性能。操作次数是确定的：同样的输入、
            同样的算法，永远得到同一个数字。
          </p>
        </div>
        <div>
          <h2 className="text-h3 text-ink">实测耗时的用处</h2>
          <p className="mt-2 text-body text-ink-2">
            耗时不是没用——但它只适合在同一台机器上做横向对比。
            页面每一张卡片都同时给了两个数字：操作次数（可比）和墙钟时间（仅供参考）。
          </p>
        </div>
      </div>
    </Shell>
  )
}