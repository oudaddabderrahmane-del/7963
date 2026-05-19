'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { AdminStatsCards } from '@/components/admin/AdminStatsCards'
import { UserTable } from '@/components/admin/UserTable'
import { ModerationQueue } from '@/components/admin/ModerationQueue'
import { PaymentTable } from '@/components/admin/PaymentTable'
import { VerificationRequests } from '@/components/admin/VerificationRequests'
import {
  LayoutDashboard, Users, Flag, DollarSign, ShieldCheck, FileText
} from 'lucide-react'

const TABS = [
  { key: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { key: 'users', label: 'Users', icon: Users },
  { key: 'reports', label: 'Reports', icon: Flag },
  { key: 'payments', label: 'Payments', icon: DollarSign },
  { key: 'verifications', label: 'Verifications', icon: ShieldCheck },
  { key: 'audit', label: 'Audit Log', icon: FileText },
]

export default function AdminPage() {
  const { user, loading: authLoading } = useAuth()
  const router = useRouter()
  const [tab, setTab] = useState('dashboard')

  useEffect(() => {
    if (!authLoading && !user) router.push('/auth/login')
  }, [user, authLoading, router])

  if (authLoading || !user) return null

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-[1400px] mx-auto px-4 sm:px-8">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-[#EAEAEA]">Admin Panel</h1>
          <p className="text-sm text-[#8F8F8F] mt-1">Platform management and moderation</p>
        </div>

        <div className="flex gap-1 mb-8 p-1 rounded-xl bg-[#111] border border-white/[0.08] overflow-x-auto">
          {TABS.map(t => {
            const Icon = t.icon
            return (
              <button
                key={t.key}
                onClick={() => setTab(t.key)}
                className={`flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${
                  tab === t.key ? 'bg-[#222] text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
                }`}
              >
                <Icon className="w-4 h-4" />
                {t.label}
              </button>
            )
          })}
        </div>

        <AnimatePresence mode="wait">
          <motion.div
            key={tab}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.15 }}
          >
            {tab === 'dashboard' && (
              <div className="space-y-6">
                <AdminStatsCards />
              </div>
            )}
            {tab === 'users' && <UserTable />}
            {tab === 'reports' && <ModerationQueue />}
            {tab === 'payments' && <PaymentTable />}
            {tab === 'verifications' && <VerificationRequests />}
            {tab === 'audit' && (
              <div className="text-center py-16 text-[#6F6F6F]">
                <FileText className="w-8 h-8 mx-auto mb-3" />
                <p className="text-sm">Audit log will appear here</p>
              </div>
            )}
          </motion.div>
        </AnimatePresence>
      </div>
    </div>
  )
}
