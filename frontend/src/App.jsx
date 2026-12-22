import { useCallback, useEffect, useState } from 'react'
import { api } from './api.js'
import { currentMonth } from './format.js'
import ClaimForm from './components/ClaimForm.jsx'
import MyClaims from './components/MyClaims.jsx'
import SummaryTiles from './components/SummaryTiles.jsx'
import SpendingCards from './components/SpendingCards.jsx'
import TeamClaims from './components/TeamClaims.jsx'

export default function App() {
  const [employees, setEmployees] = useState([])
  const [categories, setCategories] = useState([])
  const [actingId, setActingId] = useState(null)
  const [month, setMonth] = useState(currentMonth())
  const [spending, setSpending] = useState([])
  const [myClaims, setMyClaims] = useState([])
  const [teamClaims, setTeamClaims] = useState([])
  const [statusFilter, setStatusFilter] = useState('SUBMITTED')
  const [error, setError] = useState(null)

  const acting = employees.find((e) => e.id === actingId)
  const isManager = acting?.role === 'MANAGER'

  useEffect(() => {
    api
      .getEmployees()
      .then((list) => {
        setEmployees(list)
        if (list.length > 0) setActingId(list[0].id)
      })
      .catch((e) => setError(e.message))
    api
      .getCategories()
      .then(setCategories)
      .catch((e) => setError(e.message))
  }, [])

  const reload = useCallback(async () => {
    if (actingId === null || !acting) return
    try {
      const [sp, mine] = await Promise.all([
        api.getSpending(actingId, month),
        api.listClaims({ employeeId: actingId }),
      ])
      setSpending(sp)
      setMyClaims(mine)
      if (acting.role === 'MANAGER') {
        const team = await api.listClaims({
          managerId: actingId,
          status: statusFilter === 'All' ? '' : statusFilter,
        })
        setTeamClaims(team)
      } else {
        setTeamClaims([])
      }
    } catch (e) {
      setError(e.message)
    }
  }, [actingId, acting, month, statusFilter])

  useEffect(() => {
    reload()
  }, [reload])

  async function handleSubmit(body) {
    await api.createClaim(actingId, body)
    setError(null)
    await reload()
  }

  async function run(action) {
    try {
      setError(null)
      await action()
      await reload()
    } catch (e) {
      setError(e.message)
    }
  }

  function handleReject(id, comment) {
    if (!comment.trim()) {
      setError('A comment is required to reject')
      return
    }
    return run(() => api.rejectClaim(actingId, id, comment.trim()))
  }

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <div>
            <h1>Expense Claims</h1>
            <p className="tagline">Submit, track and approve expenses in one place</p>
          </div>
          <label className="inline light">
            Acting as
            <select value={actingId ?? ''} onChange={(e) => setActingId(Number(e.target.value))}>
              {employees.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.name}
                </option>
              ))}
            </select>
          </label>
        </div>
      </header>
      <main className="container">
        {error && (
          <p role="alert" className="error banner">
            {error}
          </p>
        )}
        <SummaryTiles spending={spending} claims={myClaims} />
        <SpendingCards spending={spending} month={month} onMonthChange={setMonth} />
        <ClaimForm categories={categories} onSubmit={handleSubmit} />
        <MyClaims claims={myClaims} onWithdraw={(id) => run(() => api.withdrawClaim(actingId, id))} />
        {isManager && (
          <TeamClaims
            claims={teamClaims}
            statusFilter={statusFilter}
            onFilterChange={setStatusFilter}
            onApprove={(id, c) => run(() => api.approveClaim(actingId, id, c.trim()))}
            onReject={handleReject}
          />
        )}
      </main>
    </>
  )
}
