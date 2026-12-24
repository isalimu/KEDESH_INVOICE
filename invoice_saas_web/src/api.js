import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const api = axios.create({
  baseURL: API_BASE,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      const refresh = localStorage.getItem('refresh_token')
      if (refresh) {
        try {
          const r = await axios.post(`${API_BASE}/api/auth/refresh/`, { refresh })
          localStorage.setItem('access_token', r.data.access)
          original.headers.Authorization = `Bearer ${r.data.access}`
          return api(original)
        } catch {
          localStorage.clear()
        }
      }
    }
    return Promise.reject(error)
  }
)

export { API_BASE }
export default api