// One place that talks to the backend. Adds the login token and turns errors into plain messages.
let token = null
try { token = localStorage.getItem('pm_token') } catch { /* storage blocked */ }

let onUnauthorized = null

export const getToken = () => token
export const setUnauthorizedHandler = (fn) => { onUnauthorized = fn }

export function setToken(value) {
  token = value
  try {
    if (value) localStorage.setItem('pm_token', value)
    else localStorage.removeItem('pm_token')
  } catch { /* storage blocked */ }
}

function fail(message, status) {
  const err = new Error(message)
  err.status = status
  return err
}

export async function api(path, { method = 'GET', body, form, auth = true } = {}) {
  const headers = {}
  if (auth && token) headers.Authorization = `Bearer ${token}`

  let payload
  if (form) {
    payload = form
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }

  let res
  try {
    res = await fetch(`/api${path}`, { method, headers, body: payload })
  } catch {
    throw fail("Can't reach the server. Check that the API is running.", 0)
  }

  if (res.status === 401 && auth && onUnauthorized) onUnauthorized()

  let data = null
  try { data = await res.json() } catch { /* no JSON body */ }

  if (!res.ok) {
    if (data === null && res.status >= 500) {
      throw fail("The server isn't answering. Check that the API is running (uvicorn api:app --reload).", res.status)
    }
    const detail = data?.detail
    const message = Array.isArray(detail) ? detail.map((d) => d.msg).join('. ') : detail
    throw fail(message || 'Something went wrong. Please try again.', res.status)
  }
  return data
}
