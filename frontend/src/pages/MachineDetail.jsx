import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api.js'
import { useLoad } from '../lib/useLoad.js'
import { formatTime, percent } from '../lib/format.js'
import ChatPopup from '../components/ChatPopup.jsx'
import MachineForm, { fromMachine } from '../components/MachineForm.jsx'
import Notice from '../components/Notice.jsx'
import RiskPill from '../components/RiskPill.jsx'

export default function MachineDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { data: m, error, reload } = useLoad(() => api(`/machines/${id}`), [id])
  const [editing, setEditing] = useState(false)
  const [updated, setUpdated] = useState(null)
  const [deleteError, setDeleteError] = useState('')

  const machine = updated?.id === Number(id) ? updated : m

  if (!machine) return (
    <>
      <p><Link to="/">&larr; All machines</Link></p>
      <Notice onRetry={reload}>{error}</Notice>
    </>
  )

  async function save(body) {
    setUpdated(await api(`/machines/${id}`, { method: 'PUT', body }))
    setEditing(false)
  }

  async function remove() {
    if (!window.confirm(`Delete ${machine.name}? Its history will be deleted too.`)) return
    try {
      await api(`/machines/${id}`, { method: 'DELETE' })
      navigate('/', { replace: true })
    } catch (e) {
      setDeleteError(e.message)
    }
  }

  const r = machine.readings
  const rows = [
    ['Product type', machine.type],
    ['Air temperature', `${r.air_temp} K`],
    ['Process temperature', `${r.process_temp} K`],
    ['Temperature gap', `${machine.derived.temp_gap} K`],
    ['Rotational speed', `${r.rpm} rpm`],
    ['Torque', `${r.torque} Nm`],
    ['Power', `${machine.derived.power_w} W`],
    ['Tool wear', `${r.tool_wear} min`],
  ]

  return (
    <>
      <p><Link to="/">&larr; All machines</Link></p>
      <h1>{machine.name} <RiskPill status={machine.status} label={machine.status_label} /></h1>
      <p className="muted">
        Predicted chance of failure: <strong>{percent(machine.probability)}</strong>.
        Last updated {formatTime(machine.updated_at)} by {machine.updated_by}.
      </p>
      {machine.warnings.map((w, i) => <Notice key={i} type="warning">{w}</Notice>)}
      <Notice>{deleteError}</Notice>

      <div className="two">
        <section className="card pad">
          <div className="between">
            <h2>Readings</h2>
            {!editing && <button className="btn small" onClick={() => setEditing(true)}>Edit readings</button>}
          </div>
          {editing ? (
            <MachineForm initial={fromMachine(machine)} submitLabel="Save and predict again" onSubmit={save} onCancel={() => setEditing(false)} />
          ) : (
            <table className="plain"><tbody>
              {rows.map(([k, v]) => <tr key={k}><th>{k}</th><td>{v}</td></tr>)}
            </tbody></table>
          )}
        </section>

        <section className="card pad">
          <h2>What needs attention</h2>
          {machine.reasons.length === 0 ? <p>Nothing. All readings are in a normal range.</p> : (
            <ul className="reasons">
              {machine.reasons.map((x, i) => (
                <li key={i}><strong>{x.title}</strong><p>{x.detail}</p><p className="action">{x.action}</p></li>
              ))}
            </ul>
          )}
          <p><button className="btn small danger" onClick={remove}>Delete machine</button></p>
        </section>
      </div>

      <h2>History</h2>
      <div className="card table-wrap">
        <table>
          <thead><tr><th>When</th><th>Who</th><th className="num">Air K</th><th className="num">Process K</th><th className="num">rpm</th><th className="num">Torque</th><th className="num">Wear</th><th>Result</th></tr></thead>
          <tbody>
            {machine.history.map((h, i) => (
              <tr key={i}>
                <td>{formatTime(h.changed_at)}</td><td>{h.changed_by}</td>
                <td className="num">{h.readings.air_temp}</td><td className="num">{h.readings.process_temp}</td>
                <td className="num">{h.readings.rpm}</td><td className="num">{h.readings.torque}</td><td className="num">{h.readings.tool_wear}</td>
                <td><RiskPill status={h.status} label={`${h.status_label} (${percent(h.probability)})`} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <ChatPopup machine={machine} />
    </>
  )
}
