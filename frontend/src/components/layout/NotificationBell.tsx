'use client'

import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'

const MOCK_NOTIFICATIONS = [
  { id: 1, text: 'New follower: Max Verstappen', time: '2m ago', unread: true },
  { id: 2, text: 'Your video reached 1K views', time: '15m ago', unread: true },
  { id: 3, text: 'New comment on your post', time: '1h ago', unread: false },
  { id: 4, text: 'Live stream ended: Spa Lap', time: '3h ago', unread: false },
]

export default function NotificationBell() {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  const unreadCount = MOCK_NOTIFICATIONS.filter(n => n.unread).length

  useEffect(() => {
    const handle = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handle)
    return () => document.removeEventListener('mousedown', handle)
  }, [])

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen(!open)}
        className="relative w-9 h-9 flex items-center justify-center rounded-full transition-all"
        style={{
          backgroundColor: open ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.04)',
          border: '1px solid rgba(255,255,255,0.08)',
        }}
        onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.08)'}
        onMouseLeave={e => e.currentTarget.style.backgroundColor = open ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.04)'}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.73 21a2 2 0 01-3.46 0" />
        </svg>
        {unreadCount > 0 && (
          <span className="absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full" style={{ backgroundColor: '#EAEAEA' }} />
        )}
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.96 }}
            transition={{ duration: 0.2 }}
            className="absolute right-0 top-11 w-80 rounded-xl overflow-hidden z-50"
            style={{
              backgroundColor: '#111',
              border: '1px solid rgba(255,255,255,0.08)',
              boxShadow: '0 20px 60px rgba(0,0,0,0.5)',
            }}
          >
            <div className="flex items-center justify-between px-4 py-3 border-b" style={{ borderColor: 'rgba(255,255,255,0.06)' }}>
              <span className="text-sm font-medium" style={{ color: '#EAEAEA' }}>Notifications</span>
              {unreadCount > 0 && (
                <span className="text-[10px] px-2 py-0.5 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}>
                  {unreadCount} new
                </span>
              )}
            </div>
            <div className="max-h-[320px] overflow-y-auto">
              {MOCK_NOTIFICATIONS.map(n => (
                <div
                  key={n.id}
                  className="flex items-start gap-3 px-4 py-3 transition-colors cursor-pointer"
                  style={{
                    backgroundColor: n.unread ? 'rgba(255,255,255,0.02)' : 'transparent',
                    borderBottom: '1px solid rgba(255,255,255,0.04)',
                  }}
                  onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                  onMouseLeave={e => e.currentTarget.style.backgroundColor = n.unread ? 'rgba(255,255,255,0.02)' : 'transparent'}
                >
                  <div className="w-2 h-2 rounded-full mt-1.5 shrink-0" style={{ backgroundColor: n.unread ? '#EAEAEA' : 'transparent' }} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm" style={{ color: n.unread ? '#EAEAEA' : '#8F8F8F' }}>{n.text}</p>
                    <p className="text-[10px] mt-0.5" style={{ color: '#666' }}>{n.time}</p>
                  </div>
                </div>
              ))}
            </div>
            <Link
              href="/notifications"
              onClick={() => setOpen(false)}
              className="block text-center py-3 text-xs border-t transition-colors"
              style={{ color: '#8F8F8F', borderColor: 'rgba(255,255,255,0.06)' }}
              onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#EAEAEA' }}
              onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = '#8F8F8F' }}
            >
              View all notifications
            </Link>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
