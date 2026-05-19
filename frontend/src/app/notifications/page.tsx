'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { useNotificationStore } from '@/stores/notificationStore'
import NotificationGroup from '@/components/notifications/NotificationGroup'
import LoadingShimmer from '@/components/common/LoadingShimmer'
import { useRealtimeNotifications } from '@/components/notifications/RealtimeBanner'

const FILTERS = [
  { value: 'all', label: 'All' },
  { value: 'unread', label: 'Unread' },
] as const

export default function NotificationsPage() {
  const {
    notifications,
    unreadCount,
    isLoading,
    fetchNotifications,
    markAllRead,
    getGroups,
  } = useNotificationStore()
  const [filter, setFilter] = useState<'all' | 'unread'>('all')

  useRealtimeNotifications()

  useEffect(() => {
    fetchNotifications(filter === 'unread')
  }, [fetchNotifications, filter])

  const groups = getGroups()
  const filteredNotifications = filter === 'unread'
    ? notifications.filter((n) => !n.is_read)
    : notifications
  const filteredGroups = getGroups().filter((g) =>
    g.notifications.some((n) => filter === 'all' || !n.is_read)
  )

  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-3xl mx-auto px-4 py-24">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-[#EAEAEA]">Notifications</h1>
              {unreadCount > 0 && (
                <p className="text-sm text-[#8F8F8F] mt-1">{unreadCount} unread</p>
              )}
            </div>

            <div className="flex items-center gap-3">
              <div className="flex bg-[#111111] rounded-lg p-0.5 border border-white/5">
                {FILTERS.map((f) => (
                  <button
                    key={f.value}
                    onClick={() => setFilter(f.value)}
                    className={`px-4 py-1.5 rounded-md text-xs font-medium transition-colors ${
                      filter === f.value
                        ? 'bg-white/10 text-[#EAEAEA]'
                        : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
                    }`}
                  >
                    {f.label}
                    {f.value === 'all' && notifications.length > 0 && (
                      <span className="ml-1 text-[10px] opacity-60">{notifications.length}</span>
                    )}
                  </button>
                ))}
              </div>

              {unreadCount > 0 && (
                <button
                  onClick={markAllRead}
                  className="text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors"
                >
                  Mark all read
                </button>
              )}
            </div>
          </div>

          {isLoading ? (
            <LoadingShimmer count={8} />
          ) : filteredNotifications.length === 0 ? (
            <div className="py-24 text-center">
              <div className="w-16 h-16 rounded-full bg-white/[0.02] flex items-center justify-center mx-auto mb-4">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                  <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
                  <path d="M13.73 21a2 2 0 01-3.46 0" />
                </svg>
              </div>
              <p className="text-sm text-[#8F8F8F]">No notifications yet</p>
              <p className="text-xs text-[#8F8F8F]/60 mt-1">
                {filter === 'unread' ? 'All caught up!' : 'Notifications will appear here'}
              </p>
            </div>
          ) : (
            <div>
              {filteredGroups.map((group) => (
                <NotificationGroup
                  key={group.date}
                  label={group.label}
                  notifications={
                    filter === 'unread'
                      ? group.notifications.filter((n) => !n.is_read)
                      : group.notifications
                  }
                />
              ))}
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
