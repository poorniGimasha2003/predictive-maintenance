import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useLoad } from '../lib/useLoad.js'
import { formatTime, percent } from '../lib/format.js'
import Notice from '../components/Notice.jsx'
import RiskPill from '../components/RiskPill.jsx'
import { BOT_NAME } from '../brand.js'

const TABS = [['', 'All'], ['critical', 'High risk'], ['watch', 'Medium risk'], ['healthy', 'Low risk']]

export default function Machines() {
  const [status, setStatus] = useState('')
  const [search, setSearch] = useState('')

  const { data, error, reload } = useLoad(() => {
    const params = new URLSearchParams()
    if (status) params.set('status', status)
    if (search.trim()) params.set('q', search.trim())
    return api(`/machines?${params}`)
  }, [status, search])

  const counts = data?.counts

  return (
    <>
      <div className="between">
        <div>
          <h1>Machines</h1>
          <p className="muted">Each machine's risk is predicted by the model from its latest sensor readings.</p>
        </div>
        <Link className="btn primary" to="/machines/new">Add machine</Link>
      </div>

      <div className="toolbar">
        <div className="tabs">
          {TABS.map(([value, label]) => (
            <button key={value} className={status === value ? 'active' : ''} onClick={() => setStatus(value)}>
              {label}{counts ? ` (${counts[value || 'all']})` : ''}
            </button>
          ))}
        </div>
        <input type="search" placeholder="Search by machine name" value={search}
               onChange={(e) => setSearch(e.target.value)} aria-label="Search machines" />
      </div>

      <Notice onRetry={reload}>{error}</Notice>

      {counts?.all === 0 && (
        <section className="card pad start">
          <h2>Getting started</h2>
          <ol>
            <li><strong>Upload your manuals.</strong> Go to <Link to="/manuals">Manuals</Link> and add your maintenance PDFs.</li>
            <li><strong>Add a machine.</strong> Enter its latest sensor readings. MachineMate predicts how likely it is to fail.</li>
            <li><strong>Chat with {BOT_NAME}.</strong> Open a machine and ask what to do. {BOT_NAME} answers with steps from your manuals.</li>
          </ol>
        </section>
      )}

      <div className="card table-wrap">
        <table>
          <thead>
            <tr><th>Machine</th><th>Risk</th><th>Failure chance</th><th>Main issue</th><th>Last updated</th></tr>
          </thead>
          <tbody>
            {data?.items.map((m) => (
              <tr key={m.id}>
                <td><Link to={`/machines/${m.id}`}>{m.name}</Link></td>
                <td><RiskPill status={m.status} label={m.status_label} /></td>
                <td>{percent(m.probability)}</td>
                <td>{m.main_issue || <span className="muted">None</span>}</td>
                <td className="muted">{formatTime(m.updated_at)}</td>
              </tr>
            ))}
            {data && data.items.length === 0 && (
              <tr><td colSpan={5} className="muted">
                {counts?.all === 0 ? 'No machines yet. Click "Add machine" to enter the first one.' : 'No machines match.'}
              </td></tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  )
}
