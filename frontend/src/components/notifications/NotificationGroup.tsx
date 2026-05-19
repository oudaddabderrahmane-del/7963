'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import { useNotificationStore } from '@/stores/notificationStore'
import type { Notification } from '@/lib/api/notifications'

interface NotificationGroupProps {
  label: string
  notifications: Notification[]
}

const priorityBorder: Record<string, string> = {
  critical: 'border-l-white/60',
  high: 'border-l-white/30',
  medium: 'border-l-white/15',
  low: 'border-l-transparent',
}

const typeIcons: Record<string, string> = {
  like: '♡',
  follow: '+',
  comment: '⊡',
  tip: '∑',
  subscription: '⊚',
  super_chat: '⊡',
  gift: '⊠',
  mention: '@',
  live: '●',
  system: '⊟',
  warning: '▲',
  achievement: '⟡',
}

export default function NotificationGroup({ label, notifications }: NotificationGroupProps) {
  const { markRead } = useNotificationStore()

  return (
    <div className="mb-6">
      <div className="flex items-center gap-3 mb-3 px-1">
        <span className="text-xs font-medium text-[#8F8F8F] uppercase tracking-wider">{label}</span>
        <div className="flex-1 h-px bg-white/5" />
        <span className="text-[10px] text-[#8F8F8F]/40">{notifications.length}</span>
      </div>

      <div className="space-y-1">
        {notifications.map((n, i) => (
          <motion.div
            key={n.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.03 }}
          >
            <Link
              href={n.action_url || '#'}
              onClick={() => { if (!n.is_read) markRead(n.id) }}
              className={`flex items-start gap-3 p-4 rounded-xl transition-all ${
                !n.is_read ? 'bg-white/[0.03] border border-white/5' : 'hover:bg-white/[0.02]'
              } ${priorityBorder[n.priority] || 'border-l-transparent'} border-l-2`}
            >
              <div className={`w-9 h-9 rounded-full flex items-center justify-center shrink-0 mt-0.5 ${
                n.priority === 'critical' ? 'bg-white/10' :
                n.priority === 'high' ? 'bg-white/8' :
                'bg-white/5'
              }`}>
                <span className="text-sm text-[#EAEAEA]">{typeIcons[n.event_type] || '⊡'}</span>
              </div>

              <div className="flex-1 min-w-0">
                <p className={`text-sm ${!n.is_read ? 'text-[#EAEAEA] font-medium' : 'text-[#8F8F8F]'}`}>
                  {n.title}
                </p>
                {n.body && (
                  <p className="text-xs text-[#8F8F8F]/70 mt-0.5 line-clamp-2">{n.body}</p>
                )}
                <p className="text-[10px] text-[#8F8F8F]/40 mt-1">
                  {new Date(n.created_at).toLocaleTimeString('en-US', {
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </p>
              </div>

              {!n.is_read && (
                <span className="w-1.5 h-1.5 rounded-full bg-white/40 shrink-0 mt-2" />
              )}
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
