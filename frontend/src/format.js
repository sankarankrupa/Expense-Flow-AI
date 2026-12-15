const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

export function formatMoney(value) {
  return inr.format(value)
}

export function currentMonth(now = new Date()) {
  const month = String(now.getMonth() + 1).padStart(2, '0')
  return `${now.getFullYear()}-${month}`
}

export function usagePercent(used, limit) {
  if (!limit) return 0
  return Math.min(100, Math.floor((used / limit) * 100))
}

export function usageState(percent) {
  if (percent >= 100) return 'full'
  if (percent >= 80) return 'warn'
  return 'ok'
}
