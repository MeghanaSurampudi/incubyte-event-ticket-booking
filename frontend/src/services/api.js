const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export function getToken() { return localStorage.getItem('evently_token') }
export function saveSession(token, user) {
  localStorage.setItem('evently_token', token)
  localStorage.setItem('evently_user', JSON.stringify(user))
}
export function clearSession() {
  localStorage.removeItem('evently_token')
  localStorage.removeItem('evently_user')
}
export function getSavedUser() {
  try { return JSON.parse(localStorage.getItem('evently_user') || 'null') } catch { return null }
}

export async function api(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  if (response.status === 204) return null
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || 'Something went wrong. Please try again.')
  return data
}
