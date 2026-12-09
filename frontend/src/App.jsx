import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth.jsx'
import Layout from './components/Layout.jsx'
import Login from './pages/Login.jsx'
import Machines from './pages/Machines.jsx'
import MachineDetail from './pages/MachineDetail.jsx'
import MachineNew from './pages/MachineNew.jsx'
import Manuals from './pages/Manuals.jsx'
import UsersPage from './pages/Users.jsx'

function RequireAuth({ children }) {
  const { user, ready, offline, retry } = useAuth()
  if (!ready) return <div className="center">Loading…</div>
  if (!user && offline) {
    return (
      <div className="center">
        <div>
          <p>{offline}</p>
          <button className="btn primary" onClick={retry}>Try again</button>
        </div>
      </div>
    )
  }
  if (!user) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<RequireAuth><Layout /></RequireAuth>}>
        <Route index element={<Machines />} />
        <Route path="machines/new" element={<MachineNew />} />
        <Route path="machines/:id" element={<MachineDetail />} />
        <Route path="manuals" element={<Manuals />} />
        <Route path="users" element={<UsersPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
