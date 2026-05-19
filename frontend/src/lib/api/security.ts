import apiClient from './client'
import type { SessionInfo, LoginHistoryEntry } from '@/lib/security/session'

export interface TwoFactorStatus {
  enabled: boolean
  secret?: string
  qrCodeUrl?: string
  backupCodes?: string[]
}

export interface SecuritySettings {
  emailNotifications: boolean
  loginAlerts: boolean
  deviceAlerts: boolean
  suspiciousActivityAlerts: boolean
}

export async function get2FAStatus(): Promise<TwoFactorStatus> {
  const { data } = await apiClient.get('/auth/2fa/status')
  return data
}

export async function enable2FA(): Promise<TwoFactorStatus> {
  const { data } = await apiClient.post('/auth/2fa/enable')
  return data
}

export async function verify2FAToken(token: string): Promise<{ verified: boolean; backupCodes: string[] }> {
  const { data } = await apiClient.post('/auth/2fa/verify', { token })
  return data
}

export async function disable2FA(password: string): Promise<void> {
  await apiClient.post('/auth/2fa/disable', { password })
}

export async function getSessions(): Promise<SessionInfo[]> {
  const { data } = await apiClient.get('/auth/sessions')
  return data
}

export async function revokeSession(sessionId: string): Promise<void> {
  await apiClient.delete(`/auth/sessions/${sessionId}`)
}

export async function revokeAllSessions(): Promise<void> {
  await apiClient.delete('/auth/sessions')
}

export async function getLoginHistory(page = 1, perPage = 20): Promise<{ entries: LoginHistoryEntry[]; total: number }> {
  const { data } = await apiClient.get('/auth/login-history', { params: { page, per_page: perPage } })
  return data
}

export async function getSecuritySettings(): Promise<SecuritySettings> {
  const { data } = await apiClient.get('/auth/security-settings')
  return data
}

export async function updateSecuritySettings(settings: Partial<SecuritySettings>): Promise<SecuritySettings> {
  const { data } = await apiClient.put('/auth/security-settings', settings)
  return data
}

export async function changePassword(currentPassword: string, newPassword: string): Promise<void> {
  await apiClient.post('/auth/change-password', { current_password: currentPassword, new_password: newPassword })
}
