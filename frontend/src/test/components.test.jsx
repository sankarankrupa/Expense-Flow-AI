import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import ClaimForm from '../components/ClaimForm.jsx'
import MyClaims from '../components/MyClaims.jsx'
import SpendingCards from '../components/SpendingCards.jsx'
import StatusBadge from '../components/StatusBadge.jsx'
import TeamClaims from '../components/TeamClaims.jsx'
import SummaryTiles from '../components/SummaryTiles.jsx'

const categories = [
  { id: 1, code: 'TRAVEL', name: 'Travel', perClaimLimit: 20000, monthlyLimit: 50000 },
  { id: 2, code: 'MEALS', name: 'Meals', perClaimLimit: 2000, monthlyLimit: 10000 },
]

const claim = (over = {}) => ({
  id: 1,
  employeeName: 'Alice Employee',
  categoryName: 'Meals',
  expenseDate: '2026-12-10',
  amount: 1250.5,
  description: 'Client lunch',
  status: 'SUBMITTED',
  managerComment: null,
  ...over,
})

const row = (code, name, used, monthlyLimit = 10000, perClaimLimit = 2000) => ({
  categoryId: code,
  code,
  name,
  used,
  monthlyLimit,
  remaining: Math.max(monthlyLimit - used, 0),
  perClaimLimit,
})

describe('StatusBadge', () => {
  it('shows the status text with a status class', () => {
    render(<StatusBadge status="APPROVED" />)
    expect(screen.getByText('APPROVED')).toHaveClass('badge-approved')
  })
})

describe('SpendingCards (UI-1)', () => {
  it('shows used of limit, per claim max and a progress bar', () => {
    render(
      <SpendingCards spending={[row('MEALS', 'Meals', 2500)]} month="2026-12" onMonthChange={() => {}} />,
    )
    expect(screen.getByText('₹2,500.00 of ₹10,000.00 used')).toBeInTheDocument()
    expect(screen.getByText('Per claim max ₹2,000.00')).toBeInTheDocument()
    const bar = screen.getByRole('progressbar', { name: 'Meals usage' })
    expect(bar).toHaveAttribute('aria-valuenow', '25')
    expect(bar).toHaveClass('bar-ok')
  })

  it('switches the bar state at 80 and 100 percent', () => {
    render(
      <SpendingCards
        spending={[row('A', 'Alpha', 8000), row('B', 'Beta', 10000), row('C', 'Gamma', 12000)]}
        month="2026-12"
        onMonthChange={() => {}}
      />,
    )
    expect(screen.getByRole('progressbar', { name: 'Alpha usage' })).toHaveClass('bar-warn')
    expect(screen.getByRole('progressbar', { name: 'Beta usage' })).toHaveClass('bar-full')
    const over = screen.getByRole('progressbar', { name: 'Gamma usage' })
    expect(over).toHaveClass('bar-full')
    expect(over).toHaveAttribute('aria-valuenow', '100')
  })

  it('reports month changes', async () => {
    const onMonthChange = vi.fn()
    render(<SpendingCards spending={[]} month="2026-12" onMonthChange={onMonthChange} />)
    const input = screen.getByLabelText('Month')
    expect(input).toHaveValue('2026-12')
    await userEvent.setup().clear(input)
    await userEvent.setup().type(input, '2026-11')
    await waitFor(() => expect(onMonthChange).toHaveBeenCalled())
  })
})

describe('ClaimForm (UI-2)', () => {
  async function fill(user, { amount = '1250.50', date = '2026-12-10', desc = 'Client lunch' } = {}) {
    if (amount) await user.type(screen.getByLabelText('Amount'), amount)
    if (date) await user.type(screen.getByLabelText('Expense date'), date)
    if (desc) await user.type(screen.getByLabelText('Description'), desc)
  }

  it('lists categories with their per-claim maximum', () => {
    render(<ClaimForm categories={categories} onSubmit={vi.fn()} />)
    expect(screen.getByRole('option', { name: 'Meals (max ₹2,000.00)' })).toBeInTheDocument()
  })

  it('submits typed values with the default category and clears amount and description', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn().mockResolvedValue()
    render(<ClaimForm categories={categories} onSubmit={onSubmit} />)
    await fill(user)
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    expect(onSubmit).toHaveBeenCalledWith({
      categoryId: 1,
      amount: 1250.5,
      expenseDate: '2026-12-10',
      description: 'Client lunch',
    })
    expect(await screen.findByText('Claim submitted')).toBeInTheDocument()
    expect(screen.getByLabelText('Amount')).toHaveValue(null)
    expect(screen.getByLabelText('Description')).toHaveValue('')
  })

  it('uses the selected category', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn().mockResolvedValue()
    render(<ClaimForm categories={categories} onSubmit={onSubmit} />)
    await user.selectOptions(screen.getByLabelText('Category'), '2')
    await fill(user)
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    expect(onSubmit.mock.calls[0][0].categoryId).toBe(2)
  })

  it('validates empty fields without calling the API', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn()
    render(<ClaimForm categories={categories} onSubmit={onSubmit} />)
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Please fill in all fields')
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('shows the API error and keeps the values', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn().mockRejectedValue(new Error('Amount 2000.01 exceeds the Meals per-claim limit.'))
    render(<ClaimForm categories={categories} onSubmit={onSubmit} />)
    await fill(user, { amount: '2000.01' })
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('exceeds the Meals per-claim limit')
    expect(screen.getByLabelText('Description')).toHaveValue('Client lunch')
  })

  it('refuses to submit when no categories are loaded', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn()
    render(<ClaimForm categories={[]} onSubmit={onSubmit} />)
    await fill(user)
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    expect(onSubmit).not.toHaveBeenCalled()
  })
})

describe('MyClaims (UI-3)', () => {
  it('shows an empty message', () => {
    render(<MyClaims claims={[]} onWithdraw={() => {}} />)
    expect(screen.getByText('No claims yet')).toBeInTheDocument()
  })

  it('shows Withdraw only for submitted rows and calls onWithdraw', async () => {
    const user = userEvent.setup()
    const onWithdraw = vi.fn()
    render(
      <MyClaims
        claims={[claim({ id: 1 }), claim({ id: 2, status: 'APPROVED', managerComment: 'ok' })]}
        onWithdraw={onWithdraw}
      />,
    )
    expect(screen.getAllByRole('button', { name: 'Withdraw' })).toHaveLength(1)
    expect(screen.getAllByText('₹1,250.50')).toHaveLength(2)
    expect(screen.getByText('ok')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Withdraw' }))
    expect(onWithdraw).toHaveBeenCalledWith(1)
  })
})

describe('TeamClaims (UI-4)', () => {
  const noop = () => {}

  it('shows an empty message', () => {
    render(
      <TeamClaims claims={[]} statusFilter="SUBMITTED" onFilterChange={noop} onApprove={noop} onReject={noop} />,
    )
    expect(screen.getByText('No claims')).toBeInTheDocument()
  })

  it('approves and rejects with the typed comment', async () => {
    const user = userEvent.setup()
    const onApprove = vi.fn()
    const onReject = vi.fn()
    render(
      <TeamClaims
        claims={[claim({ id: 7 })]}
        statusFilter="SUBMITTED"
        onFilterChange={noop}
        onApprove={onApprove}
        onReject={onReject}
      />,
    )
    await user.type(screen.getByLabelText('Comment for claim 7'), 'fine')
    await user.click(screen.getByRole('button', { name: 'Approve' }))
    await user.click(screen.getByRole('button', { name: 'Reject' }))
    expect(onApprove).toHaveBeenCalledWith(7, 'fine')
    expect(onReject).toHaveBeenCalledWith(7, 'fine')
  })

  it('has no action buttons for decided rows', () => {
    render(
      <TeamClaims
        claims={[claim({ status: 'APPROVED' })]}
        statusFilter="All"
        onFilterChange={noop}
        onApprove={noop}
        onReject={noop}
      />,
    )
    expect(screen.queryByRole('button', { name: 'Approve' })).not.toBeInTheDocument()
  })

  it('reports filter changes', async () => {
    const user = userEvent.setup()
    const onFilterChange = vi.fn()
    render(
      <TeamClaims
        claims={[]}
        statusFilter="SUBMITTED"
        onFilterChange={onFilterChange}
        onApprove={noop}
        onReject={noop}
      />,
    )
    await user.selectOptions(screen.getByLabelText('Status'), 'All')
    await waitFor(() => expect(onFilterChange).toHaveBeenCalledWith('All'))
  })
})

describe('SummaryTiles (UI-7)', () => {
  it('totals spending and counts claims by status', () => {
    render(
      <SummaryTiles
        spending={[row('A', 'Alpha', 1000.1), row('B', 'Beta', 2000.2)]}
        claims={[claim({ id: 1 }), claim({ id: 2, status: 'APPROVED' }), claim({ id: 3, status: 'APPROVED' })]}
      />,
    )
    expect(screen.getByTestId('tile-spent')).toHaveTextContent('₹3,000.30')
    expect(screen.getByTestId('tile-left')).toHaveTextContent('₹16,999.70')
    expect(screen.getByTestId('tile-pending')).toHaveTextContent('1')
    expect(screen.getByTestId('tile-approved')).toHaveTextContent('2')
  })

  it('shows zeroes when there is no data', () => {
    render(<SummaryTiles spending={[]} claims={[]} />)
    expect(screen.getByTestId('tile-spent')).toHaveTextContent('₹0.00')
    expect(screen.getByTestId('tile-pending')).toHaveTextContent('0')
  })
})

describe('Category identity (UI-8)', () => {
  it('colours the card and shows the amount left', () => {
    render(<SpendingCards spending={[row('MEALS', 'Meals', 2500)]} month="2026-12" onMonthChange={() => {}} />)
    expect(screen.getByTestId('spending-MEALS')).toHaveClass('cat-meals')
    expect(screen.getByText('₹7,500.00 left')).toBeInTheDocument()
  })
})
