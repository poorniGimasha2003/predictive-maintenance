import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, getToken, setToken, setUnauthorizedHandler } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)
  const [offline, setOffline] = useState('')

  const logout = useCallback(() => {
    setToken(null)
    setUser(null)
  }, [])

  useEffect(() => { setUnauthorizedHandler(logout) }, [logout])

  // Restore the session on page load. Only a rejected token signs the person out;
  // if the server is just unreachable we keep the token and offer a retry.
  const restore = useCallback(() => {
    if (!getToken()) { setReady(true); return }
    setOffline('')
    api('/auth/me')
      .then(setUser)
      .catch((e) => {
        if (e.status === 401 || e.status === 403) setToken(null)
        else setOffline(e.message)
      })
      .finally(() => setReady(true))
  }, [])

  useEffect(() => { restore() }, [restore])

  const login = async (email, password) => {
    const res = await api('/auth/login', { method: 'POST', body: { email, password }, auth: false })
    setToken(res.access_token)
    setUser(res.user)
    return res.user
  }

  return (
    <AuthContext.Provider value={{ user, ready, offline, retry: restore, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
