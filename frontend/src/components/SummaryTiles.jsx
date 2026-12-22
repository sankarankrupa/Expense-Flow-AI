import { formatMoney } from '../format.js'

export default function SummaryTiles({ spending, claims }) {
  const total = (key) => spending.reduce((sum, row) => sum + Math.round(row[key] * 100), 0) / 100
  const count = (status) => claims.filter((c) => c.status === status).length
  const tiles = [
    { key: 'spent', label: 'Spent', value: formatMoney(total('used')) },
    { key: 'left', label: 'Budget left', value: formatMoney(total('remaining')) },
    { key: 'pending', label: 'Awaiting approval', value: count('SUBMITTED') },
    { key: 'approved', label: 'Approved claims', value: count('APPROVED') },
  ]
  return (
    <section aria-label="Summary" className="tiles">
      {tiles.map((t) => (
        <div key={t.key} className={`tile tile-${t.key}`} data-testid={`tile-${t.key}`}>
          <div className="tile-label">{t.label}</div>
          <div className="tile-value">{t.value}</div>
        </div>
      ))}
    </section>
  )
}
