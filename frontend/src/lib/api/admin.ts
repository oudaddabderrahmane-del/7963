import apiClient from './client'

export interface AdminUser {
  id: string
  email: string
  displayName: string
  role: 'fan' | 'rider' | 'company' | 'admin'
  status: 'active' | 'suspended' | 'banned' | 'pending_verification'
  createdAt: string
  lastLogin: string
  followerCount: number
  videoCount: number
}

export interface AdminStats {
  totalUsers: number
  totalVideos: number
  totalViews: number
  totalRevenue: number
  activeUsers24h: number
  newUsersToday: number
  pendingReports: number
  pendingVerifications: number
}

export interface ReportItem {
  id: string
  type: 'user' | 'video' | 'comment' | 'live'
  targetId: string
  targetOwner: string
  reason: string
  reportedBy: string
  status: 'pending' | 'resolved' | 'dismissed'
  createdAt: string
}

export interface Payment {
  id: string
  userId: string
  userName: string
  amount: number
  currency: string
  method: 'stripe' | 'paypal' | 'bank' | 'crypto'
  status: 'pending' | 'completed' | 'failed' | 'refunded'
  type: 'withdrawal' | 'subscription' | 'tip' | 'super_chat'
  createdAt: string
}

export interface VerificationRequest {
  id: string
  userId: string
  userName: string
  type: 'rider' | 'company'
  documents: string[]
  status: 'pending' | 'approved' | 'rejected'
  createdAt: string
}

export async function getAdminStats(): Promise<AdminStats> {
  const { data } = await apiClient.get('/admin/stats')
  return data
}

export async function getUsers(params: { page?: number; search?: string; role?: string; status?: string } = {}): Promise<{ users: AdminUser[]; total: number }> {
  const { data } = await apiClient.get('/admin/users', { params })
  return data
}

export async function updateUserStatus(userId: string, status: string, reason?: string): Promise<void> {
  await apiClient.patch(`/admin/users/${userId}/status`, { status, reason })
}

export async function deleteUser(userId: string): Promise<void> {
  await apiClient.delete(`/admin/users/${userId}`)
}

export async function getReports(params: { page?: number; status?: string; type?: string } = {}): Promise<{ reports: ReportItem[]; total: number }> {
  const { data } = await apiClient.get('/admin/reports', { params })
  return data
}

export async function resolveReport(reportId: string, action: string): Promise<void> {
  await apiClient.post(`/admin/reports/${reportId}/resolve`, { action })
}

export async function dismissReport(reportId: string): Promise<void> {
  await apiClient.post(`/admin/reports/${reportId}/dismiss`)
}

export async function getPayments(params: { page?: number; status?: string } = {}): Promise<{ payments: Payment[]; total: number; totalRevenue: number }> {
  const { data } = await apiClient.get('/admin/payments', { params })
  return data
}

export async function processPayment(paymentId: string, action: 'approve' | 'refund' | 'fail'): Promise<void> {
  await apiClient.post(`/admin/payments/${paymentId}/${action}`)
}

export async function getVerificationRequests(params: { page?: number; status?: string } = {}): Promise<{ requests: VerificationRequest[]; total: number }> {
  const { data } = await apiClient.get('/admin/verifications', { params })
  return data
}

export async function approveVerification(requestId: string): Promise<void> {
  await apiClient.post(`/admin/verifications/${requestId}/approve`)
}

export async function rejectVerification(requestId: string, reason: string): Promise<void> {
  await apiClient.post(`/admin/verifications/${requestId}/reject`, { reason })
}

export async function getAuditLog(params: { page?: number; action?: string } = {}): Promise<{ logs: any[]; total: number }> {
  const { data } = await apiClient.get('/admin/audit-log', { params })
  return data
}
