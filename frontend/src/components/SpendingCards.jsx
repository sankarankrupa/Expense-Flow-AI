import { formatMoney, usagePercent, usageState } from '../format.js'

export default function SpendingCards({ spending, month, onMonthChange }) {
  return (
    <section aria-label="Spending">
      <div className="section-head">
        <h2>Spending</h2>
        <label className="inline">
          Month
          <input type="month" value={month} onChange={(e) => onMonthChange(e.target.value)} />
        </label>
      </div>
      <div className="cards">
        {spending.map((s) => {
          const pct = usagePercent(s.used, s.monthlyLimit)
          return (
            <div key={s.categoryId} className="card" data-testid={`spending-${s.code}`}>
              <div className="card-title">{s.name}</div>
              <div className="card-value">
                {formatMoney(s.used)} of {formatMoney(s.monthlyLimit)} used
              </div>
              <div
                role="progressbar"
                aria-label={`${s.name} usage`}
                aria-valuenow={pct}
                aria-valuemin={0}
                aria-valuemax={100}
                className={`bar bar-${usageState(pct)}`}
              >
                <div className="bar-fill" style={{ width: `${pct}%` }} />
              </div>
              <div className="card-note">Per claim max {formatMoney(s.perClaimLimit)}</div>
            </div>
          )
        })}
      </div>
    </section>
  )
}
