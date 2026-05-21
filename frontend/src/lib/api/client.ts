import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { auth } from '@/lib/firebase'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const MEDIA_API_BASE = process.env.NEXT_PUBLIC_MEDIA_API_URL || API_BASE

export const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' },
})

export const mediaClient = axios.create({
  baseURL: MEDIA_API_BASE,
  timeout: 120000,
})

async function attachToken(config: InternalAxiosRequestConfig) {
  if (auth?.currentUser) {
    try {
      const token = await auth.currentUser.getIdToken()
      config.headers.Authorization = `Bearer ${token}`
    } catch {
      // token fetch failed, proceed without auth
    }
  }
  return config
}

apiClient.interceptors.request.use(attachToken, (e) => Promise.reject(e))
mediaClient.interceptors.request.use(attachToken, (e) => Promise.reject(e))

function handleResponseError(error: AxiosError) {
  if (error.response?.status === 401 && typeof window !== 'undefined') {
    console.warn('[api] 401 — user may need to re-authenticate')
  }
  return Promise.reject(error)
}

apiClient.interceptors.response.use((r) => r, handleResponseError)
mediaClient.interceptors.response.use((r) => r, handleResponseError)

export async function apiGet<T = any>(url: string, params?: Record<string, any>) {
  const res = await apiClient.get<T>(url, { params })
  return res.data
}

export async function apiPost<T = any>(url: string, data?: any) {
  const res = await apiClient.post<T>(url, data)
  return res.data
}

export async function apiPut<T = any>(url: string, data?: any) {
  const res = await apiClient.put<T>(url, data)
  return res.data
}

export async function apiDelete<T = any>(url: string) {
  const res = await apiClient.delete<T>(url)
  return res.data
}

export default apiClient
