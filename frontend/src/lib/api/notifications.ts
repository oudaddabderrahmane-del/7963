import apiClient from './client'

export interface Notification {
  id: string
  event_type: string
  priority: string
  title: string
  body?: string
  is_read: boolean
  action_url?: string
  data?: any
  created_at: string
}

export interface NotificationsResponse {
  data: Notification[]
  total: number
  unread: number
}

export async function getNotifications(
  unreadOnly = false,
  page = 1
): Promise<NotificationsResponse> {
  const { data } = await apiClient.get('/api/v1/notifications/', {
    params: { unread_only: unreadOnly, page, page_size: 20 },
  })
  return data
}

export async function getUnreadCount(): Promise<number> {
  const { data } = await apiClient.get('/api/v1/notifications/unread-count')
  return data.data.count
}

export async function markNotificationRead(id: string): Promise<void> {
  await apiClient.post(`/api/v1/notifications/${id}/read`)
}

export async function markAllNotificationsRead(): Promise<void> {
  await apiClient.post('/api/v1/notifications/read-all')
}
