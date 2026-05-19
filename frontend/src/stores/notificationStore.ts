import { create } from 'zustand'
import {
  Notification,
  getNotifications,
  getUnreadCount,
  markNotificationRead,
  markAllNotificationsRead,
} from '@/lib/api/notifications'

type NotificationPriority = 'low' | 'medium' | 'high' | 'critical'

interface NotificationGroup {
  date: string
  label: string
  notifications: Notification[]
}

interface NotificationState {
  notifications: Notification[]
  unreadCount: number
  total: number
  isLoading: boolean
  wsConnected: boolean

  fetchNotifications: (unreadOnly?: boolean) => Promise<void>
  fetchUnreadCount: () => Promise<void>
  markRead: (id: string) => Promise<void>
  markAllRead: () => Promise<void>
  setWsConnected: (connected: boolean) => void
  addRealtimeNotification: (n: Notification) => void

  getGroups: () => NotificationGroup[]
}

export const PRIORITY_ORDER: NotificationPriority[] = ['critical', 'high', 'medium', 'low']

export function getGroupLabel(date: string): string {
  const today = new Date().toISOString().split('T')[0]
  const yesterday = new Date(Date.now() - 86400000).toISOString().split('T')[0]
  if (date === today) return 'Today'
  if (date === yesterday) return 'Yesterday'
  const d = new Date(date)
  const diff = Math.floor((Date.now() - d.getTime()) / 86400000)
  if (diff < 7) return `${diff} days ago`
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

export const useNotificationStore = create<NotificationState>((set, get) => ({
  notifications: [],
  unreadCount: 0,
  total: 0,
  isLoading: false,
  wsConnected: false,

  fetchNotifications: async (unreadOnly = false) => {
    set({ isLoading: true })
    try {
      const res = await getNotifications(unreadOnly)
      set({
        notifications: res.data,
        total: res.total,
        unreadCount: res.unread,
        isLoading: false,
      })
    } catch {
      set({ isLoading: false })
    }
  },

  fetchUnreadCount: async () => {
    try {
      const count = await getUnreadCount()
      set({ unreadCount: count })
    } catch { /* silent */ }
  },

  markRead: async (id) => {
    await markNotificationRead(id)
    set((state) => ({
      notifications: state.notifications.map((n) =>
        n.id === id ? { ...n, is_read: true } : n
      ),
      unreadCount: Math.max(0, state.unreadCount - 1),
    }))
  },

  markAllRead: async () => {
    await markAllNotificationsRead()
    set((state) => ({
      notifications: state.notifications.map((n) => ({ ...n, is_read: true })),
      unreadCount: 0,
    }))
  },

  setWsConnected: (connected) => set({ wsConnected: connected }),

  addRealtimeNotification: (n) =>
    set((state) => ({
      notifications: [n, ...state.notifications],
      unreadCount: state.unreadCount + 1,
      total: state.total + 1,
    })),

  getGroups: () => {
    const { notifications } = get()
    const groups: Record<string, Notification[]> = {}
    const sortOrder: NotificationPriority[] = ['critical', 'high', 'medium', 'low']

    notifications.forEach((n) => {
      const date = n.created_at?.split('T')[0] || 'unknown'
      if (!groups[date]) groups[date] = []
      groups[date].push(n)
    })

    return Object.entries(groups)
      .sort(([a], [b]) => b.localeCompare(a))
      .map(([date, notifs]) => ({
        date,
        label: getGroupLabel(date),
        notifications: notifs.sort((a, b) => {
          const pa = sortOrder.indexOf((a.priority as NotificationPriority) || 'low')
          const pb = sortOrder.indexOf((b.priority as NotificationPriority) || 'low')
          return pa - pb
        }),
      }))
  },
}))
