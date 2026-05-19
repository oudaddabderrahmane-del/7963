'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { getNotifications, markNotificationRead } from '@/lib/api/social'

export default function NotificationPanel({ open, onClose }: {
  open: boolean
  onClose: () => void
}) {
  const [notifications, setNotifications] = useState<any[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!open) return
    setLoading(true)
    getNotifications({ page_size: 10 })
      .then(res => setNotifications(res.data || []))
      .catch(() => setNotifications([]))
      .finally(() => setLoading(false))
  }, [open])

  const handleMarkRead = async (id: string) => {
    try {
      await markNotificationRead(id)
      setNotifications(prev => prev.map(n => n.id === id ? { ...n, is_read: true } : n))
    } catch { /* noop */ }
  }

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-[60] pt-16 sm:pt-20"
          style={{ backgroundColor: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(4px)' }}
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 40 }}
            transition={{ duration: 0.2 }}
            className="w-full max-w-sm h-full overflow-y-auto ml-auto"
            style={{ backgroundColor: '#111111', borderLeft: '1px solid rgba(255,255,255,0.08)' }}
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center justify-between p-4" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
              <h3 className="text-xs font-semibold uppercase tracking-wider" style={{ color: '#EAEAEA' }}>Notifications</h3>
              <button onClick={onClose} className="text-[10px]" style={{ color: '#8F8F8F' }}>Close</button>
            </div>
            {loading ? (
              <div className="p-6 space-y-3">
                {Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className="h-14 rounded-xl animate-pulse" style={{ backgroundColor: 'rgba(255,255,255,0.04)' }} />
                ))}
              </div>
            ) : notifications.length === 0 ? (
              <div className="p-6 text-center text-[10px]" style={{ color: 'rgba(255,255,255,0.2)' }}>
                No notifications yet
              </div>
            ) : (
              <div>
                {notifications.map((n: any) => (
                  <div key={n.id} onClick={() => handleMarkRead(n.id)}
                    className="p-4 transition-all cursor-pointer"
                    style={{ backgroundColor: n.is_read ? 'transparent' : 'rgba(255,255,255,0.02)' }}
                  >
                    <div className="flex items-start gap-3">
                      <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs shrink-0"
                        style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}
                      >
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                          <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
                          <path d="M13.73 21a2 2 0 01-3.46 0" />
                        </svg>
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-xs leading-relaxed" style={{ color: n.is_read ? '#8F8F8F' : '#EAEAEA' }}>
                          {n.message || n.content || 'New notification'}
                        </p>
                        <p className="text-[9px] mt-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
                          {n.created_at ? new Date(n.created_at).toLocaleDateString() : 'Just now'}
                        </p>
                      </div>
                      {!n.is_read && (
                        <span className="w-1.5 h-1.5 rounded-full mt-1.5 shrink-0" style={{ backgroundColor: '#EAEAEA' }} />
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
