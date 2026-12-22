import { Link } from 'react-router-dom'
import { findAlgorithm } from './catalog'
import { algorithmsForExtension } from './extensions'

export function FromAlgorithmBanner({
  slug,
  note = '· 看完可以再回去对照',
}: {
  slug: string | null
  note?: string
}) {
  const item = slug ? findAlgorithm(slug) : undefined
  if (!item) return null
  return (
    <div
      data-from-algorithm
      className="mt-5 inline-flex flex-wrap items-center gap-x-2 gap-y-1 rounded-md border border-accent/25 bg-accent-subtle px-3 py-2 text-body-sm text-ink-2"
    >
      <span className="text-ink-3">来自算法库</span>
      <Link
        to={`/algorithms/${item.slug}`}
        className="font-medium text-accent underline-offset-4 hover:underline"
      >
        {item.name}
      </Link>
      <span className="text-ink-3">{note}</span>
    </div>
  )
}

export function RelatedAlgorithms({
  to,
  heading = '相关算法',
}: {
  to: string
  heading?: string
}) {
  const items = algorithmsForExtension(to)
    .map((slug) => findAlgorithm(slug))
    .filter((item): item is NonNullable<typeof item> => Boolean(item))

  if (items.length === 0) return null

  return (
    <section
      data-related-algorithms
      className="mt-12 max-w-[1200px] border-t border-line pt-8"
    >
      <p className="text-label uppercase text-ink-3">{heading}</p>
      <div className="mt-3 flex flex-wrap gap-2">
        {items.map((item) => (
          <Link
            key={item.slug}
            to={`/algorithms/${item.slug}`}
            className="inline-flex items-center gap-1.5 rounded-full border border-line bg-surface px-3 py-1.5 text-body-sm text-ink-2 transition-colors hover:border-line-strong hover:text-ink"
          >
            {item.name}
            <span aria-hidden>→</span>
          </Link>
        ))}
      </div>
    </section>
  )
}
