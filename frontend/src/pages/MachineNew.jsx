import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import MachineForm from '../components/MachineForm.jsx'

export default function MachineNew() {
  const navigate = useNavigate()

  async function save(body) {
    const m = await api('/machines', { method: 'POST', body })
    navigate(`/machines/${m.id}`)
  }

  return (
    <>
      <p><Link to="/">&larr; All machines</Link></p>
      <h1>Add a machine</h1>
      <p className="muted">Enter the machine's latest sensor readings. The model predicts its risk of failure as soon as you save.</p>
      <div className="card pad">
        <MachineForm withName submitLabel="Save and predict" onSubmit={save} />
      </div>
    </>
  )
}
