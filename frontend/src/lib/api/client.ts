import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { auth } from '@/lib/firebase'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.request.use(async (config: InternalAxiosRequestConfig) => {
  if (auth?.currentUser) {
    const token = await auth.currentUser.getIdToken()
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      console.warn('Auth error — user may need to re-authenticate')
    }
    return Promise.reject(error)
  }
)

export default apiClient
