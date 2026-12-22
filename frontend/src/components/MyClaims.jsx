import { formatMoney } from '../format.js'
import StatusBadge from './StatusBadge.jsx'

export default function MyClaims({ claims, onWithdraw }) {
  return (
    <section aria-label="My claims">
      <h2>My claims</h2>
      {claims.length === 0 ? (
        <p className="muted">No claims yet</p>
      ) : (
        <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Category</th>
              <th className="num">Amount</th>
              <th>Description</th>
              <th>Status</th>
              <th>Manager comment</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {claims.map((c) => (
              <tr key={c.id}>
                <td>{c.expenseDate}</td>
                <td>{c.categoryName}</td>
                <td className="num">{formatMoney(c.amount)}</td>
                <td>{c.description}</td>
                <td>
                  <StatusBadge status={c.status} />
                </td>
                <td>{c.managerComment || ''}</td>
                <td>
                  {c.status === 'SUBMITTED' && (
                    <button onClick={() => onWithdraw(c.id)}>Withdraw</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      )}
    </section>
  )
}
