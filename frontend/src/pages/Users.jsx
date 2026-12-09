import { useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { useLoad } from '../lib/useLoad.js'
import Notice from '../components/Notice.jsx'

const EMPTY = { name: '', email: '', password: '' }

export default function Users() {
  const { user: me } = useAuth()
  const { data, error, reload } = useLoad(() => api('/users'))
  const [form, setForm] = useState(EMPTY)
  const [message, setMessage] = useState(null)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function create(e) {
    e.preventDefault()
    setMessage(null)
    try {
      await api('/users', { method: 'POST', body: form })
      setMessage({ type: 'success', text: `Account created for ${form.name}.` })
      setForm(EMPTY)
      reload()
    } catch (err) {
      setMessage({ type: 'error', text: err.message })
    }
  }

  async function change(id, body, text) {
    setMessage(null)
    try {
      await api(`/users/${id}`, { method: 'PATCH', body })
      setMessage({ type: 'success', text })
      reload()
    } catch (err) {
      setMessage({ type: 'error', text: err.message })
    }
  }

  function newPassword(u) {
    const pw = window.prompt(`New password for ${u.name} (8 to 72 characters):`)
    if (pw) change(u.id, { password: pw }, 'Password updated.')
  }

  return (
    <>
      <h1>Users</h1>
      <p className="muted">Everyone here signs in as a supervisor. Add the people who look after your machines.</p>
      <form className="card pad form" onSubmit={create}>
        <h2>Add a person</h2>
        <label>Full name<input required minLength={2} value={form.name} onChange={set('name')} /></label>
        <label>Email<input type="email" required value={form.email} onChange={set('email')} /></label>
        <label>Temporary password<input type="password" required minLength={8} maxLength={72} autoComplete="new-password" value={form.password} onChange={set('password')} /></label>
        <button className="btn primary">Create account</button>
      </form>

      {message && <Notice type={message.type}>{message.text}</Notice>}
      <Notice onRetry={reload}>{error}</Notice>

      <div className="card table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Email</th><th>Status</th><th /></tr></thead>
          <tbody>
            {data?.map((u) => (
              <tr key={u.id}>
                <td>{u.name}{u.id === me.id && <span className="muted"> (you)</span>}</td>
                <td>{u.email}</td>
                <td>{u.active ? 'Active' : 'Switched off'}</td>
                <td className="num">
                  <button className="btn small" onClick={() => newPassword(u)}>Set password</button>{' '}
                  {u.id !== me.id && (
                    <button className="btn small" onClick={() => change(u.id, { active: !u.active }, u.active ? `${u.name} can no longer sign in.` : `${u.name} can sign in again.`)}>
                      {u.active ? 'Switch off' : 'Switch on'}
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
