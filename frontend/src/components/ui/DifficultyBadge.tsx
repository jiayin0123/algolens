import { cn } from '../../lib/cn'

export type Difficulty = 'beginner' | 'intermediate' | 'advanced'

const STYLE: Record<Difficulty, { label: string; className: string }> = {
  // 用 -ink 变体而不是主色：12px 小字贴在浅底上需要 4.5:1
  beginner: { label: '入门', className: 'bg-success-subtle text-success-ink' },
  intermediate: { label: '进阶', className: 'bg-warning-subtle text-warning-ink' },
  advanced: { label: '高阶', className: 'bg-danger-subtle text-danger-ink' },
}

export function DifficultyBadge({
  level,
  className,
}: {
  level: Difficulty
  className?: string
}) {
  const { label, className: tone } = STYLE[level]
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2 py-0.5 text-label whitespace-nowrap',
        tone,
        className,
      )}
    >
      {label}
    </span>
  )
}
