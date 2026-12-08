import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { DifficultyBadge } from '../components/ui/DifficultyBadge'
import { useFunctionTopics } from '../features/functions/useFunctionRun'
import { cn } from '../lib/cn'

/** 第一阶段的三个演示，首页直接给出入口 */
const EXPERIMENTS = [
  {
    slug: 'call-stack',
    title: '函数调用与返回',
    summary: '参数传进去、局部变量长出来、返回值带回来——一次完整的调用。',
    difficulty: 'beginner' as const,
    steps: '9 步',
  },
  {
    slug: 'multi-params',
    title: '多参数传递',
    summary: '三个参数按位置绑定到形参，各自成为独立的局部变量。',
    difficulty: 'beginner' as const,
    steps: '约 20 步',
  },
  {
    slug: 'nested-calls',
    title: '多层函数调用',
    summary: 'A 调 B、B 调 C：栈长到四层，再一层层收回。',
    difficulty: 'intermediate' as const,
    steps: '19 步',
  },
]

export function FunctionsPage() {
  const { data: topics } = useFunctionTopics()

  const pending = topics?.filter((topic) => !topic.available) ?? []

  return (
    <main className="container-page pb-24">
      <header className="max-w-[44em] pt-14">
        <p className="text-label uppercase text-ink-3">函数实验室</p>
        <h1 className="mt-3 text-display-2 text-ink">
          代码跑起来之后<span className="text-accent">，</span>到底发生了什么
        </h1>
        <p className="mt-5 text-body-lg text-ink-2">
          参数怎么绑定、局部变量活多久、调用栈怎么长起来又怎么收回去。
          每一步都能单步回放，代码行、调用栈和变量始终对齐。
        </p>
      </header>

      {/* 核心实验：三张可进入的卡片 */}
      <section className="mt-12">
        <div className="flex items-baseline justify-between">
          <h2 className="text-h2 text-ink">第一阶段的三个实验</h2>
          <span className="font-mono text-data text-ink-3">基于真实执行</span>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-3">
          {EXPERIMENTS.map((experiment, index) => (
            <Link
              key={experiment.slug}
              to={`/functions/${experiment.slug}`}
              className="group flex flex-col rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
            >
              <div className="flex items-start justify-between gap-3">
                <span className="font-mono text-data text-ink-3">
                  {String(index + 1).padStart(2, '0')}
                </span>
                <DifficultyBadge level={experiment.difficulty} />
              </div>

              <h3 className="mt-3 text-h3 text-ink">{experiment.title}</h3>
              <p className="mt-2 min-h-[3.2em] text-body-sm text-ink-2">{experiment.summary}</p>

              <div className="mt-4 flex items-center justify-between border-t border-line pt-3">
                <span className="font-mono text-[11px] text-ink-3">{experiment.steps}</span>
                <span className="flex items-center gap-1 text-[11px] text-ink">
                  进入实验
                  <ArrowRight size={12} className="transition-transform group-hover:translate-x-0.5" />
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* 学习主题：明确区分已开放 / 即将开放 */}
      <section className="mt-16 border-t border-line pt-12">
        <h2 className="text-h2 text-ink">学习主题</h2>
        <p className="mt-2 max-w-[38em] text-body text-ink-2">
          函数相关的问题可以拆成六块。第一阶段先把「函数调用」讲透，
          其余五块会陆续开放——它们复用同一套调用栈可视化。
        </p>

        <div className="mt-6 grid gap-px overflow-hidden rounded-md border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
          {(topics ?? []).map((topic) => (
            <div
              key={topic.id}
              className={cn(
                'p-5',
                // 不用 /70 半透明：网格底色会透上来把背景压暗，
                // 10.5px 的小字就掉到 4.5:1 以下了
                topic.available ? 'bg-surface' : 'bg-canvas-subtle',
              )}
            >
              <div className="flex items-baseline justify-between gap-2">
                <h3
                  className={cn(
                    'text-h3',
                    topic.available ? 'text-ink' : 'text-ink-2',
                  )}
                >
                  {topic.name}
                </h3>
                <span
                  className={cn(
                    'rounded-full px-1.5 py-0.5 font-mono text-[10px]',
                    topic.available
                      ? 'bg-success-subtle text-success-ink'
                      : 'bg-canvas-subtle text-ink-3',
                  )}
                >
                  {topic.available ? '已开放' : '即将开放'}
                </span>
              </div>
              <p className="mt-1 font-mono text-[10.5px] text-ink-3">{topic.en}</p>
              <p className="mt-2 text-body-sm text-ink-2">{topic.summary}</p>
            </div>
          ))}
        </div>
      </section>

      {pending.length > 0 && (
        <p className="mt-6 text-[11.5px] text-ink-3">
          即将开放的 {pending.length} 个主题暂时没有入口页，避免留下点不动的链接。
        </p>
      )}
    </main>
  )
}