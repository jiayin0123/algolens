import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Button } from '../components/ui/Button'
import { CATALOG, CATEGORIES } from '../features/algorithms/catalog'
import { MiniSortDemo } from '../features/visualization/MiniSortDemo'

// 从目录推导，避免加算法后首页数字过期
const TOTAL = CATALOG.length
const LIVE = CATALOG.filter((item) => item.available).length
const KINDS = new Set(
  CATALOG.filter((item) => item.available).map((item) => item.inputKind ?? 'array'),
).size

const SPECS = [
  { label: '已上线', value: String(LIVE) },
  { label: '规划中', value: String(TOTAL) },
  { label: '可视化形态', value: String(KINDS + 1) },
  { label: '主题', value: '2' },
]

const LEGEND = [
  { label: '正在比较', tone: 'bg-viz-compare' },
  { label: '正在交换', tone: 'bg-viz-swap' },
  { label: '已经就位', tone: 'bg-viz-sorted' },
]

const CATEGORY_ROWS = CATEGORIES.map((category) => {
  const members = CATALOG.filter((item) => item.category === category.id)
  return {
    id: category.id,
    name: category.name,
    items: members.map((item) => item.name).join(' · '),
    count: members.length,
    live: members.filter((item) => item.available).length,
  }
})

const PRINCIPLES = [
  {
    index: '01',
    title: '源码级同步',
    body: '每一步都锚定到具体的代码行。行号由 Python 执行器在调用栈上自动捕获，而不是手写常量——改代码不会错位。',
  },
  {
    index: '02',
    title: '可回退的帧',
    body: '每个步骤保存完整状态快照，任意一帧都能独立重建。所以前进、后退、拖动进度条都是常数时间，回退不需要重放。',
  },
  {
    index: '03',
    title: '真实执行',
    body: '不是预设好的动画脚本。Python 跑真实的算法，把每一次比较、交换、访问记录下来，动画只是这份记录的投影。',
  },
]

const LEARNING_PATH = [
  {
    to: '/algorithms',
    tag: '学',
    title: '先看一遍算法',
    body: '逐帧看状态、代码行和复杂度，先把“为什么这样动”看明白。',
    action: '进入算法库',
  },
  {
    to: '/playground',
    tag: '练',
    title: '自己写一遍',
    body: '从算法库带入示例输入和练习骨架，改代码、运行、看自己的 trace。',
    action: '进入练习场',
  },
  {
    to: '/functions',
    tag: '拆',
    title: '拆开看运行',
    body: '调用栈、作用域、对象引用：把程序内部发生的事看清楚。',
    action: '进入函数实验室',
  },
  {
    to: '/scheduling',
    tag: '看',
    title: '看它在系统里怎么跑',
    body: '进程调度、时间片轮转、死锁：把算法放到操作系统里再看一次。',
    action: '进入进程管理',
  },
] as const

export function HomePage() {
  return (
    <main id="top">
      {/* ── Hero ───────────────────────────────────────────── */}
      <section className="relative overflow-hidden">
        <div className="bg-dotgrid pointer-events-none absolute inset-0 opacity-70" aria-hidden />
        <div className="container-page relative pt-16 pb-14 lg:pt-24 lg:pb-20">
          <div className="grid gap-14 lg:grid-cols-[minmax(0,1fr)_252px] lg:gap-20">
            {/* 大屏上标题块整体右移一点：
                容器满宽时它会贴着屏幕边缘（24px），和右侧数据栏不平衡。 */}
            <div className="lg:pl-14">
              <p className="flex items-center gap-2 text-label uppercase text-ink-3">
                <span className="size-1 rounded-full bg-accent" aria-hidden />
                Interactive Algorithm Visualization
              </p>

              <h1 className="mt-6 text-display-1 text-ink">
                看见算法，
                <br />
                而不只是背下来<span className="text-accent">。</span>
              </h1>

              <p className="mt-7 max-w-[31em] text-body-lg text-ink-2">
                逐帧回放每一次比较与交换。源码行、数据结构、动画与讲解始终同步——
                你能看见它停在哪一行，也说得出它为什么这样动。
              </p>

              <div className="mt-10 flex flex-wrap items-center gap-3">
                <Button to="/algorithms" variant="primary" size="lg">
                  开始探索
                  <ArrowRight size={15} strokeWidth={2} />
                </Button>
                <Button href="#demo" variant="secondary" size="lg">
                  看运行演示
                </Button>
              </div>

              <p className="mt-8 font-mono text-data text-ink-3">
                免登录 · 双主题 · 支持自定义输入
              </p>
            </div>

            <aside className="hidden lg:block">
              <dl className="border-t border-line">
                {SPECS.map((spec) => (
                  <div
                    key={spec.label}
                    className="flex items-baseline justify-between gap-4 border-b border-line py-4"
                  >
                    <dt className="text-label uppercase text-ink-3">{spec.label}</dt>
                    <dd className="tabular font-mono text-[20px] leading-none font-medium text-ink">
                      {spec.value}
                    </dd>
                  </div>
                ))}
              </dl>
              <p className="mt-5 text-body-sm leading-relaxed text-ink-3">
                面向数据结构与算法课程设计，
                <br />
                也适合面试前的快速回顾。
              </p>

              <div className="mt-9">
                <p className="text-label uppercase text-ink-3">颜色语义</p>
                <ul className="mt-3 space-y-2">
                  {LEGEND.map((item) => (
                    <li
                      key={item.label}
                      className="flex items-center gap-2 text-body-sm text-ink-2"
                    >
                      <span className={`size-2 rounded-full ${item.tone}`} aria-hidden />
                      {item.label}
                    </li>
                  ))}
                </ul>
              </div>
            </aside>
          </div>
        </div>
      </section>

      {/* ── 运行演示 ───────────────────────────────────────── */}
      <section id="demo" className="scroll-mt-24">
        <div className="container-wide">
          <div className="mx-auto max-w-[1200px] px-0">
            <MiniSortDemo />
            <p className="mt-4 text-center text-body-sm text-ink-3">
              这是真实运行的冒泡排序，不是录屏。暂停在任意一步，看柱子、说明与计数如何对齐。
            </p>
          </div>
        </div>
      </section>

      {/* ── 学习路径 ───────────────────────────────────────── */}
      <section id="learning-path" className="mt-20 scroll-mt-24 lg:mt-28">
        <div className="container-page">
          <p className="text-label uppercase text-ink-3">学习路径</p>
          <h2 className="mt-3 text-h1 text-ink">看会了，还要自己写出来</h2>
          <p className="mt-4 max-w-[42em] text-body-lg text-ink-2">
            前两站是主闭环：算法库 ⇄ 练习场。后两站是往下深挖的支线，把代码和系统接起来。
          </p>
          <ol className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            {LEARNING_PATH.map((step, index) => (
              <li key={step.to}>
                <Link
                  to={step.to}
                  className="group flex h-full flex-col rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
                >
                  <div className="flex items-center justify-between gap-3">
                    <span className="font-mono text-data text-ink-3">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                    <span className="rounded-full bg-canvas-subtle px-2 py-0.5 text-[11px] text-ink-2">
                      {step.tag}
                    </span>
                  </div>
                  <h3 className="mt-5 text-h3 text-ink">{step.title}</h3>
                  <p className="mt-2 flex-1 text-body-sm text-ink-2">{step.body}</p>
                  <span className="mt-5 inline-flex items-center gap-1.5 text-[12px] text-ink-2">
                    {step.action}
                    <ArrowRight
                      size={13}
                      className="transition-transform group-hover:translate-x-0.5"
                      aria-hidden
                    />
                  </span>
                </Link>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* ── 算法库索引 ─────────────────────────────────────── */}
      <section id="catalog" className="mt-20 scroll-mt-24 border-y border-line bg-canvas-subtle lg:mt-28">
        <div className="container-page py-20">
          <div className="flex flex-wrap items-end justify-between gap-6">
            <div>
              <p className="text-label uppercase text-ink-3">算法库</p>
              <h2 className="mt-3 text-h1 text-ink">按学习路径组织</h2>
            </div>
            <p className="font-mono text-data text-ink-3">
              共 {TOTAL} 个算法 · 已上线 {LIVE} 个
            </p>
          </div>

          <div className="mt-12 border-t border-line">
            {CATEGORY_ROWS.map((category, index) => (
              <Link
                key={category.id}
                to={`/algorithms?category=${category.id}`}
                className="grid grid-cols-[28px_1fr_auto] items-baseline gap-4 border-b border-line py-5 transition-colors duration-[var(--dur-base)] hover:bg-surface md:grid-cols-[36px_140px_1fr_auto]"
              >
                <span className="font-mono text-data text-ink-3">
                  {String(index + 1).padStart(2, '0')}
                </span>
                <span className="text-h3 text-ink">{category.name}</span>
                <span className="col-start-2 row-start-2 text-body-sm text-ink-3 md:col-start-3 md:row-start-1">
                  {category.items}
                </span>
                <span className="tabular col-start-3 row-start-1 font-mono text-data text-ink-3 md:col-start-4">
                  {category.live}
                  <span className="text-ink-3/70">/{category.count}</span>
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ── 设计原则 ───────────────────────────────────────── */}
      <section id="principles" className="scroll-mt-24">
        <div className="container-page py-20 lg:py-28">
          <div className="max-w-[32em]">
            <p className="text-label uppercase text-ink-3">设计原则</p>
            <h2 className="mt-3 text-h2 text-ink">同步不是特效，是架构</h2>
            <p className="mt-4 text-body text-ink-2">
              大多数算法可视化看起来在动，但代码高亮和状态是两套东西。
              AlgoLens 把它们压成同一份数据：一个步骤，一个快照，一个行号。
            </p>
          </div>

          <div className="mt-12 grid gap-px overflow-hidden rounded-md border border-line bg-line md:grid-cols-3">
            {PRINCIPLES.map((item) => (
              <article key={item.index} className="bg-canvas p-7">
                <span className="font-mono text-data text-ink-3">{item.index}</span>
                <h3 className="mt-5 text-h3 text-ink">{item.title}</h3>
                <p className="mt-3 text-body-sm leading-relaxed text-ink-2">{item.body}</p>
              </article>
            ))}
          </div>
        </div>
      </section>
    </main>
  )
}
