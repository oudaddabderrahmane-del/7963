'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { LogIn, XCircle, MapPin, Globe } from 'lucide-react'

interface LoginEntry {
  id: string
  ip: string
  location: string | null
  device: string
  browser: string
  success: boolean
  timestamp: string
}

const MOCK_LOGINS: LoginEntry[] = [
  { id: '1', ip: '192.168.1.1', location: 'Casablanca, MA', device: 'Windows Desktop', browser: 'Chrome 125', success: true, timestamp: '10 min ago' },
  { id: '2', ip: '192.168.1.2', location: 'Rabat, MA', device: 'iPhone 15 Pro', browser: 'Safari', success: true, timestamp: '2h ago' },
  { id: '3', ip: '203.0.113.5', location: null, device: 'Unknown', browser: 'Firefox', success: false, timestamp: '1d ago' },
  { id: '4', ip: '192.168.1.1', location: 'Casablanca, MA', device: 'Windows Desktop', browser: 'Chrome 125', success: true, timestamp: '3d ago' },
  { id: '5', ip: '10.0.0.1', location: 'Marrakech, MA', device: 'Android Phone', browser: 'Chrome Mobile', success: true, timestamp: '5d ago' },
  { id: '6', ip: '198.51.100.7', location: null, device: 'macOS', browser: 'Safari', success: false, timestamp: '1w ago' },
]

export function LoginHistory() {
  const [filter, setFilter] = useState<'all' | 'success' | 'failed'>('all')

  const filtered = MOCK_LOGINS.filter(e => {
    if (filter === 'success') return e.success
    if (filter === 'failed') return !e.success
    return true
  })

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        {(['all', 'success', 'failed'] as const).map(f => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`text-xs px-3 py-1.5 rounded-lg transition-colors ${
              filter === f ? 'bg-white/10 text-[#EAEAEA]' : 'bg-white/5 text-[#8F8F8F] hover:bg-white/10'
            }`}
          >
            {f === 'all' ? 'All' : f === 'success' ? 'Successful' : 'Failed'}
          </button>
        ))}
      </div>

      <div className="space-y-2">
        {filtered.map((entry, i) => (
          <motion.div
            key={entry.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.03 }}
            className="flex items-center justify-between p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]"
          >
            <div className="flex items-center gap-3">
              <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${
                entry.success ? 'bg-green-500/10' : 'bg-red-500/10'
              }`}>
                {entry.success ? (
                  <LogIn className="w-4 h-4 text-green-400" />
                ) : (
                  <XCircle className="w-4 h-4 text-red-400" />
                )}
              </div>
              <div>
                <p className="text-sm text-[#EAEAEA] font-medium">{entry.device}</p>
                <div className="flex items-center gap-3 text-xs text-[#6F6F6F] mt-0.5">
                  <span>{entry.browser}</span>
                  <span className="flex items-center gap-1">
                    <Globe className="w-3 h-3" />
                    {entry.ip}
                  </span>
                  {entry.location && (
                    <span className="flex items-center gap-1">
                      <MapPin className="w-3 h-3" />
                      {entry.location}
                    </span>
                  )}
                </div>
              </div>
            </div>
            <span className="text-xs text-[#6F6F6F] whitespace-nowrap">{entry.timestamp}</span>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
