import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { DifficultyBadge } from '../components/ui/DifficultyBadge'
import { useFunctionSummaries, useFunctionTopics } from '../features/functions/useFunctionRun'
import { cn } from '../lib/cn'
import type { FunctionSummaryItem, FunctionTopic } from '../types/function'

/** 按主题分组；主题顺序以 TOPICS 为准，不依赖接口返回顺序 */
function groupByTopic(
  topics: FunctionTopic[] | null,
  demos: FunctionSummaryItem[] | null,
): { topic: FunctionTopic; demos: FunctionSummaryItem[] }[] {
  if (!topics || !demos) return []
  return topics
    .filter((topic) => topic.available)
    .map((topic) => ({
      topic,
      demos: demos.filter((demo) => demo.topic === topic.id),
    }))
    .filter((group) => group.demos.length > 0)
}

export function FunctionsPage() {
  const { data: topics } = useFunctionTopics()
  const demos = useFunctionSummaries()

  const pending = topics?.filter((topic) => !topic.available) ?? []
  const groups = groupByTopic(topics, demos)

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

      {/* 已开放的实验：按主题分组，入口全部来自接口，不手写清单 */}
      {groups.map((group) => (
        <section key={group.topic.id} className="mt-12">
          <div className="flex flex-wrap items-baseline justify-between gap-3">
            <div className="flex items-baseline gap-3">
              <h2 className="text-h2 text-ink">{group.topic.name}</h2>
              <span className="font-mono text-data text-ink-3">{group.topic.en}</span>
            </div>
            <span className="font-mono text-data text-ink-3">
              {group.demos.length} 个实验 · 基于真实执行
            </span>
          </div>
          <p className="mt-2 max-w-[42em] text-body text-ink-2">{group.topic.summary}</p>

          <div className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {group.demos.map((demo, index) => (
              <Link
                key={demo.slug}
                to={`/functions/${demo.slug}`}
                className="group flex flex-col rounded-md border border-line bg-surface p-5 transition-[transform,border-color,box-shadow] duration-[var(--dur-base)] hover:-translate-y-0.5 hover:border-line-strong hover:shadow-panel"
              >
                <div className="flex items-start justify-between gap-3">
                  <span className="font-mono text-data text-ink-3">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                  <DifficultyBadge level={demo.difficulty} />
                </div>

                <h3 className="mt-3 text-h3 text-ink">{demo.title}</h3>
                <p className="mt-2 min-h-[3.6em] text-body-sm text-ink-2">{demo.summary}</p>

                <div className="mt-4 flex items-center justify-end border-t border-line pt-3">
                  <span className="flex items-center gap-1 text-[11px] text-ink">
                    进入实验
                    <ArrowRight
                      size={12}
                      className="transition-transform group-hover:translate-x-0.5"
                    />
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </section>
      ))}

      {/* 学习主题：明确区分已开放 / 即将开放 */}
      <section className="mt-16 border-t border-line pt-12">
        <h2 className="text-h2 text-ink">学习主题</h2>
        <p className="mt-2 max-w-[38em] text-body text-ink-2">
          函数相关的问题可以拆成六块，目前开放五块——只有面向对象还留着。
          它们复用同一套调用栈可视化，只是演示代码不同。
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