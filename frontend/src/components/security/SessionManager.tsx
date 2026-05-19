'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Monitor, Smartphone, Tablet, XCircle, Clock, MapPin } from 'lucide-react'
import type { SessionInfo } from '@/lib/security/session'

const MOCK_SESSIONS: SessionInfo[] = [
  {
    id: 'current',
    device: 'Desktop',
    browser: 'Chrome 125',
    os: 'Windows 11',
    ip: '192.168.1.1',
    location: 'Casablanca, MA',
    isCurrent: true,
    lastActive: 'Now',
    createdAt: '2024-01-15T10:00:00Z',
  },
  {
    id: 's2',
    device: 'iPhone 15 Pro',
    browser: 'Safari',
    os: 'iOS 17.4',
    ip: '192.168.1.2',
    location: 'Rabat, MA',
    isCurrent: false,
    lastActive: '2h ago',
    createdAt: '2024-03-01T08:30:00Z',
  },
  {
    id: 's3',
    device: 'Android Tablet',
    browser: 'Chrome Mobile',
    os: 'Android 14',
    ip: '192.168.1.3',
    location: 'Marrakech, MA',
    isCurrent: false,
    lastActive: '1d ago',
    createdAt: '2024-02-20T15:00:00Z',
  },
]

function DeviceIcon({ device }: { device: string }) {
  if (device.toLowerCase().includes('iphone') || device.toLowerCase().includes('android phone')) {
    return <Smartphone className="w-5 h-5 text-[#8F8F8F]" />
  }
  if (device.toLowerCase().includes('ipad') || device.toLowerCase().includes('tablet')) {
    return <Tablet className="w-5 h-5 text-[#8F8F8F]" />
  }
  return <Monitor className="w-5 h-5 text-[#8F8F8F]" />
}

export function SessionManager() {
  const [sessions, setSessions] = useState(MOCK_SESSIONS)
  const [confirmRevoke, setConfirmRevoke] = useState<string | null>(null)

  const revokeSession = (id: string) => {
    setSessions(prev => prev.filter(s => s.id !== id))
    setConfirmRevoke(null)
  }

  return (
    <div className="space-y-3">
      {sessions.map((session, i) => (
        <motion.div
          key={session.id}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.05 }}
          className="flex items-start justify-between p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
        >
          <div className="flex gap-3">
            <DeviceIcon device={session.device} />
            <div>
              <div className="flex items-center gap-2">
                <p className="text-sm font-medium text-[#EAEAEA]">
                  {session.device}
                </p>
                {session.isCurrent && (
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 font-medium">
                    Current
                  </span>
                )}
              </div>
              <p className="text-xs text-[#8F8F8F] mt-0.5">
                {session.browser} on {session.os}
              </p>
              <div className="flex items-center gap-3 mt-1.5 text-xs text-[#6F6F6F]">
                <span className="flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {session.lastActive}
                </span>
                {session.location && (
                  <span className="flex items-center gap-1">
                    <MapPin className="w-3 h-3" />
                    {session.location}
                  </span>
                )}
                <span className="font-mono">{session.ip}</span>
              </div>
            </div>
          </div>

          <div className="relative">
            {!session.isCurrent && (
              <>
                {confirmRevoke === session.id ? (
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => revokeSession(session.id)}
                      className="text-xs px-3 py-1.5 rounded-lg bg-red-500/10 text-red-400 hover:bg-red-500/20 transition-colors"
                    >
                      Confirm
                    </button>
                    <button
                      onClick={() => setConfirmRevoke(null)}
                      className="text-xs px-3 py-1.5 rounded-lg bg-white/5 text-[#8F8F8F] hover:bg-white/10 transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <button
                    onClick={() => setConfirmRevoke(session.id)}
                    className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                  >
                    <XCircle className="w-4 h-4 text-[#6F6F6F] hover:text-red-400 transition-colors" />
                  </button>
                )}
              </>
            )}
          </div>
        </motion.div>
      ))}
    </div>
  )
}
