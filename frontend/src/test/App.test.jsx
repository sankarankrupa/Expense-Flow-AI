import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../api.js', () => ({
  api: {
    getEmployees: vi.fn(),
    getCategories: vi.fn(),
    getSpending: vi.fn(),
    listClaims: vi.fn(),
    createClaim: vi.fn(),
    withdrawClaim: vi.fn(),
    approveClaim: vi.fn(),
    rejectClaim: vi.fn(),
  },
}))

import App from '../App.jsx'
import { api } from '../api.js'

const employees = [
  { id: 1, name: 'Carol Manager', role: 'MANAGER', managerId: null },
  { id: 2, name: 'Alice Employee', role: 'EMPLOYEE', managerId: 1 },
]
const categories = [{ id: 2, code: 'MEALS', name: 'Meals', perClaimLimit: 2000, monthlyLimit: 10000 }]
const spending = [
  {
    categoryId: 2,
    code: 'MEALS',
    name: 'Meals',
    used: 2500,
    monthlyLimit: 10000,
    remaining: 7500,
    perClaimLimit: 2000,
  },
]
const submitted = {
  id: 5,
  employeeId: 2,
  employeeName: 'Alice Employee',
  categoryName: 'Meals',
  expenseDate: '2026-12-10',
  amount: 1250.5,
  description: 'Client lunch',
  status: 'SUBMITTED',
  managerComment: null,
}

beforeEach(() => {
  vi.clearAllMocks()
  api.getEmployees.mockResolvedValue(employees)
  api.getCategories.mockResolvedValue(categories)
  api.getSpending.mockResolvedValue(spending)
  api.listClaims.mockResolvedValue([])
  api.createClaim.mockResolvedValue({})
  api.withdrawClaim.mockResolvedValue(null)
  api.approveClaim.mockResolvedValue({})
  api.rejectClaim.mockResolvedValue({})
})

describe('App', () => {
  it('loads the first employee (a manager) and shows all regions', async () => {
    api.listClaims.mockImplementation(async (f) => (f.managerId ? [submitted] : []))
    render(<App />)
    expect(await screen.findByText('₹2,500.00 of ₹10,000.00 used')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Team claims' })).toBeInTheDocument()
    expect(await screen.findByText('Client lunch')).toBeInTheDocument()
    expect(api.getSpending).toHaveBeenCalledWith(1, expect.stringMatching(/^\d{4}-\d{2}$/))
    expect(api.listClaims).toHaveBeenCalledWith({ managerId: 1, status: 'SUBMITTED' })
  })

  it('hides team claims for a regular employee and switches data', async () => {
    const user = userEvent.setup()
    render(<App />)
    await screen.findByText('₹2,500.00 of ₹10,000.00 used')
    await user.selectOptions(screen.getByLabelText('Acting as'), '2')
    await waitFor(() => expect(api.getSpending).toHaveBeenCalledWith(2, expect.any(String)))
    expect(screen.queryByRole('heading', { name: 'Team claims' })).not.toBeInTheDocument()
    expect(api.listClaims).toHaveBeenCalledWith({ employeeId: 2 })
  })

  it('reloads spending when the month changes', async () => {
    const user = userEvent.setup()
    render(<App />)
    await screen.findByText('₹2,500.00 of ₹10,000.00 used')
    const input = screen.getByLabelText('Month')
    await user.clear(input)
    await user.type(input, '2026-11')
    await waitFor(() => expect(api.getSpending).toHaveBeenCalledWith(1, '2026-11'))
  })

  it('submits a claim as the acting employee and reloads', async () => {
    const user = userEvent.setup()
    render(<App />)
    await screen.findByText('₹2,500.00 of ₹10,000.00 used')
    await user.selectOptions(screen.getByLabelText('Acting as'), '2')
    await waitFor(() => expect(api.getSpending).toHaveBeenCalledWith(2, expect.any(String)))
    await user.type(screen.getByLabelText('Amount'), '1250.50')
    await user.type(screen.getByLabelText('Expense date'), '2026-12-10')
    await user.type(screen.getByLabelText('Description'), 'Client lunch')
    const calls = api.getSpending.mock.calls.length
    await user.click(screen.getByRole('button', { name: 'Submit claim' }))
    await waitFor(() =>
      expect(api.createClaim).toHaveBeenCalledWith(2, {
        categoryId: 2,
        amount: 1250.5,
        expenseDate: '2026-12-10',
        description: 'Client lunch',
      }),
    )
    await waitFor(() => expect(api.getSpending.mock.calls.length).toBeGreaterThan(calls))
  })

  it('withdraws a submitted claim', async () => {
    const user = userEvent.setup()
    api.listClaims.mockImplementation(async (f) => (f.employeeId === 2 ? [submitted] : []))
    render(<App />)
    await screen.findByText('₹2,500.00 of ₹10,000.00 used')
    await user.selectOptions(screen.getByLabelText('Acting as'), '2')
    await user.click(await screen.findByRole('button', { name: 'Withdraw' }))
    expect(api.withdrawClaim).toHaveBeenCalledWith(2, 5)
  })

  it('approves from the team table with a trimmed comment', async () => {
    const user = userEvent.setup()
    api.listClaims.mockImplementation(async (f) => (f.managerId ? [submitted] : []))
    render(<App />)
    await user.type(await screen.findByLabelText('Comment for claim 5'), '  fine ')
    await user.click(screen.getByRole('button', { name: 'Approve' }))
    await waitFor(() => expect(api.approveClaim).toHaveBeenCalledWith(1, 5, 'fine'))
  })

  it('rejects with a comment (UI-5)', async () => {
    const user = userEvent.setup()
    api.listClaims.mockImplementation(async (f) => (f.managerId ? [submitted] : []))
    render(<App />)
    await user.type(await screen.findByLabelText('Comment for claim 5'), 'No receipt')
    await user.click(screen.getByRole('button', { name: 'Reject' }))
    await waitFor(() => expect(api.rejectClaim).toHaveBeenCalledWith(1, 5, 'No receipt'))
  })

  it('does not call the API when rejecting without a comment (UI-5)', async () => {
    const user = userEvent.setup()
    api.listClaims.mockImplementation(async (f) => (f.managerId ? [submitted] : []))
    render(<App />)
    await screen.findByLabelText('Comment for claim 5')
    await user.click(screen.getByRole('button', { name: 'Reject' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('A comment is required to reject')
    expect(api.rejectClaim).not.toHaveBeenCalled()
    await user.type(screen.getByLabelText('Comment for claim 5'), '   ')
    await user.click(screen.getByRole('button', { name: 'Reject' }))
    expect(api.rejectClaim).not.toHaveBeenCalled()
  })

  it('reloads with no status filter when All is chosen', async () => {
    const user = userEvent.setup()
    render(<App />)
    await screen.findByRole('heading', { name: 'Team claims' })
    await user.selectOptions(screen.getByLabelText('Status'), 'All')
    await waitFor(() => expect(api.listClaims).toHaveBeenCalledWith({ managerId: 1, status: '' }))
  })

  it('shows an action error in the page alert', async () => {
    const user = userEvent.setup()
    api.listClaims.mockImplementation(async (f) => (f.managerId ? [submitted] : []))
    api.approveClaim.mockRejectedValue(new Error('Claim is APPROVED, only SUBMITTED can be decided.'))
    render(<App />)
    await screen.findByLabelText('Comment for claim 5')
    await user.click(screen.getByRole('button', { name: 'Approve' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('only SUBMITTED can be decided')
  })

  it('shows an error when the initial load fails', async () => {
    api.getEmployees.mockRejectedValue(new Error('boom'))
    api.getCategories.mockRejectedValue(new Error('boom'))
    render(<App />)
    const alerts = await screen.findAllByRole('alert')
    expect(within(alerts[0]).getByText('boom')).toBeInTheDocument()
  })

  it('shows an error when reloading data fails', async () => {
    api.getSpending.mockRejectedValue(new Error('load failed'))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('load failed')
  })
})
