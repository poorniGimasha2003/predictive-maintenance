import { useState } from 'react'
import Notice from './Notice.jsx'

// One input per sensor. `hint` tells the person where the number comes from.
const FIELDS = [
  { key: 'air_temp', label: 'Air temperature', unit: 'K', hint: 'Room temperature around the machine. Usually 295 to 305.', step: '0.1' },
  { key: 'process_temp', label: 'Process temperature', unit: 'K', hint: 'Temperature of the machine process. Usually 305 to 314.', step: '0.1' },
  { key: 'rpm', label: 'Rotational speed', unit: 'rpm', hint: 'Spindle speed. Usually 1200 to 2900.', step: '1' },
  { key: 'torque', label: 'Torque', unit: 'Nm', hint: 'Turning force. Usually 4 to 77.', step: '0.1' },
  { key: 'tool_wear', label: 'Tool wear', unit: 'min', hint: 'Minutes the current tool has been used. Usually 0 to 250.', step: '1' },
]

export const EMPTY = { name: '', type: 'M', air_temp: '', process_temp: '', rpm: '', torque: '', tool_wear: '' }

export function fromMachine(m) {
  return { name: m.name, type: m.type, ...Object.fromEntries(Object.keys(m.readings).filter((k) => k !== 'type').map((k) => [k, String(m.readings[k])])) }
}

export default function MachineForm({ initial = EMPTY, withName = false, submitLabel, onSubmit, onCancel }) {
  const [v, setV] = useState(initial)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setV({ ...v, [k]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    setError('')
    setBusy(true)
    const body = { type: v.type }
    for (const f of FIELDS) body[f.key] = Number(v[f.key])
    if (withName) body.name = v.name.trim()
    try {
      await onSubmit(body)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <form className="form" onSubmit={submit}>
      {withName && (
        <label>Machine name
          <input required maxLength={40} value={v.name} onChange={set('name')} placeholder="e.g. Lathe 1" />
        </label>
      )}
      <label>Product type
        <select value={v.type} onChange={set('type')}>
          <option value="L">L (low quality product)</option>
          <option value="M">M (medium quality product)</option>
          <option value="H">H (high quality product)</option>
        </select>
        <span className="hint">The quality grade of what this machine makes.</span>
      </label>
      {FIELDS.map((f) => (
        <label key={f.key}>{f.label} ({f.unit})
          <input type="number" required step={f.step} min="0" inputMode="decimal" value={v[f.key]} onChange={set(f.key)} />
          <span className="hint">{f.hint}</span>
        </label>
      ))}
      <Notice>{error}</Notice>
      <div className="row">
        <button className="btn primary" disabled={busy}>{busy ? 'Predicting...' : submitLabel}</button>
        {onCancel && <button type="button" className="btn" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  )
}
