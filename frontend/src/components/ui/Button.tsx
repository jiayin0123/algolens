import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { cn } from '../../lib/cn'

type Variant = 'primary' | 'secondary' | 'ghost'
type Size = 'md' | 'lg'

const VARIANTS: Record<Variant, string> = {
  primary: 'bg-ink text-canvas hover:bg-ink/90',
  secondary:
    'border border-line bg-surface text-ink hover:border-line-strong hover:bg-surface-hover',
  ghost: 'text-ink-2 hover:bg-surface-hover hover:text-ink',
}

const SIZES: Record<Size, string> = {
  md: 'h-9 px-4',
  lg: 'h-11 px-5',
}

interface ButtonProps {
  variant?: Variant
  size?: Size
  /** 站内路由 */
  to?: string
  /** 页内锚点 */
  href?: string
  onClick?: () => void
  className?: string
  children: ReactNode
  'aria-label'?: string
}

export function Button({
  variant = 'secondary',
  size = 'md',
  to,
  href,
  onClick,
  className,
  children,
  ...rest
}: ButtonProps) {
  const classes = cn(
    'inline-flex items-center justify-center gap-2 rounded-sm text-body-sm font-medium whitespace-nowrap',
    'transition-[background-color,border-color,color,transform] duration-[var(--dur-base)]',
    'active:scale-[0.985]',
    VARIANTS[variant],
    SIZES[size],
    className,
  )

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {children}
      </Link>
    )
  }

  if (href) {
    return (
      <a href={href} className={classes} {...rest}>
        {children}
      </a>
    )
  }

  return (
    <button type="button" onClick={onClick} className={classes} {...rest}>
      {children}
    </button>
  )
}
