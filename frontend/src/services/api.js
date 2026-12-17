const base = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '')

let session = null
let refreshing = null
const listeners = new Set()

export const getSession = () => session
export function watchSession(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}
export function setSession(value) {
  session = value
  listeners.forEach((listener) => listener(value))
}

async function request(path, { method = 'GET', body, token } = {}) {
  const response = await fetch(`${base}/api${path}`, {
    method,
    headers: {
      ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  })
  if (!response.ok) {
    const problem = await response.json().catch(() => ({}))
    const error = new Error(
      typeof problem.detail === 'string' ? problem.detail : 'The request could not be completed.',
    )
    error.status = response.status
    throw error
  }
  if (response.status === 204) return null
  if (response.headers.get('Content-Type')?.includes('application/json')) return response.json()
  return response.blob()
}

export async function api(path, options = {}) {
  const active = options.auth ? session : null
  try {
    return await request(path, { ...options, token: active?.access_token })
  } catch (error) {
    if (error.status !== 401 || !active || !options.auth) throw error
    if (session === active && !refreshing) {
      refreshing = request('/auth/refresh', {
        method: 'POST',
        body: { refresh_token: active.refresh_token },
      })
        .then((value) => {
          if (session === active) setSession(value)
        })
        .catch((refreshError) => {
          if (session === active) setSession(null)
          throw refreshError
        })
        .finally(() => {
          refreshing = null
        })
    }
    if (refreshing) await refreshing
    if (!session || session.user.email !== active.user.email) throw error
    return request(path, { ...options, token: session.access_token })
  }
}

export function download(filename, data) {
  const blob =
    data instanceof Blob ? data : new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
