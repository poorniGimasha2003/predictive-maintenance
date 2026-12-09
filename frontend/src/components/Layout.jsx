import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import Logo from './Logo.jsx'

export default function Layout() {
  const { user, logout } = useAuth()
  return (
    <>
      <header className="topbar">
        <Logo light size={34} />
        <nav>
          <NavLink to="/" end>Machines</NavLink>
          <NavLink to="/manuals">Manuals</NavLink>
          <NavLink to="/users">Users</NavLink>
        </nav>
        <div className="who">
          <span>{user.name}</span>
          <button className="btn small ghost" onClick={logout}>Sign out</button>
        </div>
      </header>
      <main className="page"><Outlet /></main>
    </>
  )
}
