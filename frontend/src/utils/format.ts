export function formatDate(value: string) {
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime())
    ? value
    : new Intl.DateTimeFormat(undefined, {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      }).format(parsed)
}

export function formatPercent(value: number | null | undefined) {
  return value == null ? '—' : `${Math.round(value)}%`
}
