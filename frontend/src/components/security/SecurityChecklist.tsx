'use client'

import { motion } from 'framer-motion'
import { Shield, Key, Smartphone, Lock, CheckCircle, AlertTriangle } from 'lucide-react'

interface SecurityItem {
  id: string
  label: string
  description: string
  completed: boolean
  icon: typeof Shield
  action: string
}

const MOCK_ITEMS: SecurityItem[] = [
  { id: 'password', label: 'Strong Password', description: 'Your password meets all security requirements', completed: true, icon: Key, action: 'Change Password' },
  { id: '2fa', label: 'Two-Factor Authentication', description: 'Add an extra layer of security to your account', completed: false, icon: Smartphone, action: 'Enable 2FA' },
  { id: 'email', label: 'Verified Email', description: 'Your email address is verified', completed: true, icon: Shield, action: 'Manage' },
  { id: 'phone', label: 'Phone Number', description: 'Add a phone number for account recovery', completed: false, icon: Lock, action: 'Add Phone' },
]

export function SecurityChecklist() {
  return (
    <div className="space-y-2">
      {MOCK_ITEMS.map((item, i) => (
        <motion.div
          key={item.id}
          initial={{ opacity: 0, x: -8 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.05 }}
          className="flex items-center justify-between p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
        >
          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
              item.completed ? 'bg-green-500/10' : 'bg-yellow-500/10'
            }`}>
              {item.completed ? (
                <CheckCircle className="w-5 h-5 text-green-400" />
              ) : (
                <item.icon className="w-5 h-5 text-yellow-400" />
              )}
            </div>
            <div>
              <p className="text-sm font-medium text-[#EAEAEA]">{item.label}</p>
              <p className="text-xs text-[#8F8F8F] mt-0.5">{item.description}</p>
            </div>
          </div>
          <button className="text-xs px-3 py-1.5 rounded-lg bg-white/5 text-[#8F8F8F] hover:bg-white/10 hover:text-[#EAEAEA] transition-colors">
            {item.action}
          </button>
        </motion.div>
      ))}
      <div className="flex items-center gap-2 mt-4 p-3 rounded-xl bg-blue-500/5 border border-blue-500/10">
        <AlertTriangle className="w-4 h-4 text-blue-400 flex-shrink-0" />
        <p className="text-xs text-blue-300">Complete all items for maximum account security.</p>
      </div>
    </div>
  )
}
