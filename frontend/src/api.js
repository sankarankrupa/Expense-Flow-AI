async function request(path, { method = 'GET', body, employeeId } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (employeeId !== undefined && employeeId !== null) headers['X-Employee-Id'] = String(employeeId)

  const res = await fetch(`/api${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  if (res.status === 204) return null

  let data = null
  try {
    data = await res.json()
  } catch {
    data = null
  }

  if (!res.ok) {
    const err = new Error(data?.error?.message || `Request failed (${res.status})`)
    err.code = data?.error?.code || 'HTTP_ERROR'
    err.status = res.status
    throw err
  }
  return data
}

function qs(params) {
  const entries = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')
  if (entries.length === 0) return ''
  return '?' + new URLSearchParams(entries).toString()
}

export const api = {
  getEmployees: () => request('/employees'),
  getCategories: () => request('/categories'),
  getSpending: (employeeId, month) => request(`/employees/${employeeId}/spending${qs({ month })}`),
  listClaims: (filters = {}) => request(`/claims${qs(filters)}`),
  createClaim: (employeeId, body) => request('/claims', { method: 'POST', body, employeeId }),
  withdrawClaim: (employeeId, id) => request(`/claims/${id}`, { method: 'DELETE', employeeId }),
  approveClaim: (employeeId, id, comment) =>
    request(`/claims/${id}/approve`, {
      method: 'PATCH',
      employeeId,
      body: comment ? { comment } : undefined,
    }),
  rejectClaim: (employeeId, id, comment) =>
    request(`/claims/${id}/reject`, {
      method: 'PATCH',
      employeeId,
      body: comment ? { comment } : undefined,
    }),
}
