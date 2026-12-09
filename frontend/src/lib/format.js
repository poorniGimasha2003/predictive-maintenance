export const percent = (p) => (p > 0 && p < 0.01 ? '<1%' : `${Math.round(p * 100)}%`)

export function formatDate(seconds) {
  if (!seconds) return '-'
  return new Date(seconds * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
}

export function formatTime(iso) {
  if (!iso) return '-'
  return new Date(iso).toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}
