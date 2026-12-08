export function LogoMark({ size = 22 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden
      className="shrink-0"
    >
      <circle cx="9.25" cy="12" r="6.25" stroke="currentColor" strokeWidth="1.6" />
      <circle cx="14.75" cy="12" r="6.25" stroke="var(--accent)" strokeWidth="1.6" />
    </svg>
  )
}
