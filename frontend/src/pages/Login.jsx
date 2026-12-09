import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { Activity, BookOpen, Eye, EyeOff, MessagesSquare } from 'lucide-react'
import { useAuth } from '../auth.jsx'
import { APP_TAGLINE, BOT_NAME } from '../brand.js'
import Gear from '../components/Gear.jsx'
import { LogoMark } from '../components/Logo.jsx'
import Notice from '../components/Notice.jsx'

const FEATURES = [
  [Activity, 'Spot problems early'],
  [MessagesSquare, `Chat with ${BOT_NAME}`],
  [BookOpen, 'Answers from your manuals'],
]

export default function Login() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/" replace />

  async function submit(e) {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email, password)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div className="stage">
      {/* moving background: gears turning slowly and a pulse line that never stops */}
      <div className="bg" aria-hidden="true">
        <Gear className="g1" /><Gear className="g2" /><Gear className="g3" />
        <Gear className="g4" /><Gear className="g5" /><Gear className="g6" />
        <svg className="bg-pulse" viewBox="0 0 1200 120" preserveAspectRatio="none">
          <path d="M0 70 H260 L300 25 L345 105 L385 10 L425 85 H640 L680 45 L720 85 H1200" />
        </svg>
      </div>

      <div className="stage-content">
        <div className="hero">
          <span className="hero-logo"><LogoMark size={64} /></span>
          <h1>Keep every machine running.</h1>
          <p>{APP_TAGLINE}</p>
        </div>

        <form className="login-card" onSubmit={submit}>
          <h2>Supervisor sign in</h2>
          <p className="muted">Welcome back. Sign in to see your machines.</p>

          <label>Email
            <input type="email" required autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@company.com" />
          </label>
          <label>Password
            <span className="password">
              <input type={show ? 'text' : 'password'} required autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
              <button type="button" onClick={() => setShow(!show)} aria-label={show ? 'Hide password' : 'Show password'}>
                {show ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </span>
          </label>

          <Notice>{error}</Notice>
          <button className="btn primary big shine" disabled={busy}>{busy ? 'Signing in...' : 'Sign in'}</button>
          <p className="muted small center-text">Accounts are created by a supervisor on the Users page.</p>
        </form>

        <ul className="features">
          {FEATURES.map(([Icon, label]) => <li key={label}><Icon size={16} /> {label}</li>)}
        </ul>
      </div>
    </div>
  )
}
