import { useState } from 'react'
import { formatMoney } from '../format.js'

export default function ClaimForm({ categories, onSubmit }) {
  const [categoryId, setCategoryId] = useState('')
  const [amount, setAmount] = useState('')
  const [expenseDate, setExpenseDate] = useState('')
  const [description, setDescription] = useState('')
  const [message, setMessage] = useState(null)
  const [error, setError] = useState(null)

  const selectedCategory = categoryId || (categories[0] ? String(categories[0].id) : '')

  async function handleSubmit(e) {
    e.preventDefault()
    setMessage(null)
    setError(null)
    if (!selectedCategory || !amount || !expenseDate || !description.trim()) {
      setError('Please fill in all fields')
      return
    }
    try {
      await onSubmit({
        categoryId: Number(selectedCategory),
        amount: Number(amount),
        expenseDate,
        description: description.trim(),
      })
      setAmount('')
      setDescription('')
      setMessage('Claim submitted')
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section aria-label="Submit a claim">
      <h2>Submit a claim</h2>
      <form onSubmit={handleSubmit} className="form">
        <label>
          Category
          <select value={selectedCategory} onChange={(e) => setCategoryId(e.target.value)}>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} (max {formatMoney(c.perClaimLimit)})
              </option>
            ))}
          </select>
        </label>
        <label>
          Amount
          <input
            type="number"
            step="0.01"
            min="0"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
          />
        </label>
        <label>
          Expense date
          <input type="date" value={expenseDate} onChange={(e) => setExpenseDate(e.target.value)} />
        </label>
        <label className="grow">
          Description
          <input
            type="text"
            maxLength={200}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </label>
        <button type="submit" className="primary">
          Submit claim
        </button>
      </form>
      {message && <p className="success">{message}</p>}
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
    </section>
  )
}
