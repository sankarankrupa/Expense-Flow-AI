import { afterEach, describe, expect, it, vi } from 'vitest'
import { api } from '../api.js'

function mockFetch(status, body) {
  const fn = vi.fn().mockResolvedValue({
    status,
    ok: status >= 200 && status < 300,
    json: async () => {
      if (body === undefined) throw new Error('no body')
      return body
    },
  })
  vi.stubGlobal('fetch', fn)
  return fn
}

afterEach(() => vi.unstubAllGlobals())

describe('api', () => {
  it('GET sends no body or employee header', async () => {
    const fn = mockFetch(200, [{ id: 1 }])
    expect(await api.getEmployees()).toEqual([{ id: 1 }])
    expect(fn).toHaveBeenCalledWith('/api/employees', {
      method: 'GET',
      headers: {},
      body: undefined,
    })
  })

  it('read helpers hit the right paths', async () => {
    const fn = mockFetch(200, [])
    await api.getCategories()
    await api.getSpending(2, '2026-12')
    await api.getSpending(2)
    expect(fn.mock.calls.map((c) => c[0])).toEqual([
      '/api/categories',
      '/api/employees/2/spending?month=2026-12',
      '/api/employees/2/spending',
    ])
  })

  it('listClaims builds a query string and drops empty filters', async () => {
    const fn = mockFetch(200, [])
    await api.listClaims({ managerId: 1, status: '' })
    await api.listClaims({ employeeId: 2, status: 'SUBMITTED' })
    await api.listClaims()
    expect(fn.mock.calls.map((c) => c[0])).toEqual([
      '/api/claims?managerId=1',
      '/api/claims?employeeId=2&status=SUBMITTED',
      '/api/claims',
    ])
  })

  it('createClaim sends JSON and the employee header', async () => {
    const fn = mockFetch(201, { id: 9 })
    await api.createClaim(2, { amount: 10 })
    const [url, init] = fn.mock.calls[0]
    expect(url).toBe('/api/claims')
    expect(init.method).toBe('POST')
    expect(init.headers).toEqual({ 'Content-Type': 'application/json', 'X-Employee-Id': '2' })
    expect(init.body).toBe(JSON.stringify({ amount: 10 }))
  })

  it('withdrawClaim handles 204 with no body', async () => {
    const fn = mockFetch(204)
    expect(await api.withdrawClaim(2, 5)).toBeNull()
    expect(fn.mock.calls[0][0]).toBe('/api/claims/5')
    expect(fn.mock.calls[0][1].method).toBe('DELETE')
  })

  it('approve and reject send the comment only when present', async () => {
    const fn = mockFetch(200, {})
    await api.approveClaim(1, 4, 'ok')
    await api.approveClaim(1, 4, '')
    await api.rejectClaim(1, 4, 'No receipt')
    expect(fn.mock.calls[0][0]).toBe('/api/claims/4/approve')
    expect(fn.mock.calls[0][1].body).toBe(JSON.stringify({ comment: 'ok' }))
    expect(fn.mock.calls[1][1].body).toBeUndefined()
    expect(fn.mock.calls[2][0]).toBe('/api/claims/4/reject')
    expect(fn.mock.calls[2][1].body).toBe(JSON.stringify({ comment: 'No receipt' }))
  })

  it('throws the server error message, code and status', async () => {
    mockFetch(422, { error: { code: 'OVER_CLAIM_LIMIT', message: 'Too much.' } })
    await expect(api.createClaim(2, {})).rejects.toMatchObject({
      message: 'Too much.',
      code: 'OVER_CLAIM_LIMIT',
      status: 422,
    })
  })

  it('throws a generic error when the body is not JSON', async () => {
    mockFetch(500)
    await expect(api.getEmployees()).rejects.toMatchObject({
      message: 'Request failed (500)',
      code: 'HTTP_ERROR',
    })
  })
})
