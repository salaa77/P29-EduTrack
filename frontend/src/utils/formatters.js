export function formatNumber(value, decimals = 0) {
  if (value == null || !Number.isFinite(Number(value))) {
    return '—'
  }

  return new Intl.NumberFormat('fr-FR', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(Number(value))
}

export function formatScore(value) {
  return value == null
    ? '—'
    : `${formatNumber(value, 2)}/20`
}

export function formatPercent(value) {
  return value == null
    ? '—'
    : `${formatNumber(value, 2)} %`
}

export function getInitials(firstName = '', lastName = '') {
  return `${firstName.charAt(0)}${lastName.charAt(0)}`
    .toUpperCase()
}

export function formatDate(value) {
  if (!value) return '—'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return '—'

  return date.toLocaleDateString('fr-FR')
}