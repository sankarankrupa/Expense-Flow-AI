import { useState } from 'react'
import { formatMoney } from '../format.js'
import StatusBadge from './StatusBadge.jsx'

const FILTERS = ['SUBMITTED', 'APPROVED', 'REJECTED', 'WITHDRAWN', 'All']

function Row({ claim, onApprove, onReject }) {
  const [comment, setComment] = useState('')
  return (
    <tr>
      <td className="who">
        <span className="avatar" aria-hidden="true">
          {claim.employeeName
            .split(' ')
            .map((w) => w[0])
            .join('')}
        </span>
        {claim.employeeName}
      </td>
      <td>{claim.categoryName}</td>
      <td>{claim.expenseDate}</td>
      <td className="num">{formatMoney(claim.amount)}</td>
      <td>{claim.description}</td>
      <td>
        <StatusBadge status={claim.status} />
      </td>
      <td>
        {claim.status === 'SUBMITTED' && (
          <>
            <input
              aria-label={`Comment for claim ${claim.id}`}
              placeholder="Comment"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
            />
            <button onClick={() => onApprove(claim.id, comment)}>Approve</button>
            <button onClick={() => onReject(claim.id, comment)}>Reject</button>
          </>
        )}
      </td>
    </tr>
  )
}

export default function TeamClaims({ claims, statusFilter, onFilterChange, onApprove, onReject }) {
  return (
    <section aria-label="Team claims">
      <div className="section-head">
        <h2>Team claims</h2>
        <label className="inline">
          Status
          <select value={statusFilter} onChange={(e) => onFilterChange(e.target.value)}>
            {FILTERS.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </select>
        </label>
      </div>
      {claims.length === 0 ? (
        <p className="muted">No claims</p>
      ) : (
        <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Category</th>
              <th>Date</th>
              <th className="num">Amount</th>
              <th>Description</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {claims.map((c) => (
              <Row key={c.id} claim={c} onApprove={onApprove} onReject={onReject} />
            ))}
          </tbody>
        </table>
        </div>
      )}
    </section>
  )
}
