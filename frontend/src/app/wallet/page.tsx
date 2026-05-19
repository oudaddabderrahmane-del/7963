'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

interface WalletData {
  balance: number
  pending: number
  lifetime_earnings: number
  currency: string
}

interface Transaction {
  id: string
  type: string
  amount: number
  status: string
  description: string
  created_at: string
}

interface Payout {
  id: string
  amount: number
  method: string
  status: string
  created_at: string
}

type Tab = 'overview' | 'transactions' | 'payouts'

const STATUS_COLORS: Record<string, string> = {
  completed: 'text-green-400 bg-green-400/10',
  pending: 'text-yellow-400 bg-yellow-400/10',
  failed: 'text-red-400 bg-red-400/10',
}

const TYPE_ICONS: Record<string, string> = {
  tip: '💸',
  subscription: '📡',
  super_chat: '💬',
  withdrawal: '🏧',
  gift: '🎁',
  payout: '💰',
}

function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-2xl bg-white/[0.04] ${className}`} />
}

function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4">
        <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
      </div>
      <p className="text-[#8F8F8F] text-sm mb-4">{message}</p>
      <button onClick={onRetry} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">
        Retry
      </button>
    </div>
  )
}

function EmptyState({ icon, title, description }: { icon: string; title: string; description: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <span className="text-4xl mb-4">{icon}</span>
      <p className="text-[#EAEAEA] font-semibold mb-1">{title}</p>
      <p className="text-[#8F8F8F] text-sm">{description}</p>
    </div>
  )
}

function BalanceSkeleton() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {[1, 2, 3].map(i => (
        <div key={i} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
          <Skeleton className="h-4 w-24 mb-3" />
          <Skeleton className="h-8 w-32 mb-2" />
          <Skeleton className="h-3 w-20" />
        </div>
      ))}
    </div>
  )
}

function TransactionSkeleton() {
  return (
    <div className="space-y-3">
      {[1, 2, 3, 4, 5].map(i => (
        <div key={i} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center gap-4">
          <Skeleton className="w-10 h-10 rounded-full" />
          <div className="flex-1">
            <Skeleton className="h-4 w-40 mb-2" />
            <Skeleton className="h-3 w-24" />
          </div>
          <Skeleton className="h-6 w-16 rounded-lg" />
        </div>
      ))}
    </div>
  )
}

export default function WalletPage() {
  const { user } = useAuth()
  const userId = user?.uid

  const [activeTab, setActiveTab] = useState<Tab>('overview')
  const [wallet, setWallet] = useState<WalletData | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [payouts, setPayouts] = useState<Payout[]>([])
  const [loading, setLoading] = useState(true)
  const [transLoading, setTransLoading] = useState(false)
  const [payoutLoading, setPayoutLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [transError, setTransError] = useState<string | null>(null)
  const [payoutError, setPayoutError] = useState<string | null>(null)
  const [payoutAmount, setPayoutAmount] = useState('')
  const [payoutMethod, setPayoutMethod] = useState('stripe')
  const [submittingPayout, setSubmittingPayout] = useState(false)
  const [payoutSuccess, setPayoutSuccess] = useState(false)

  const fetchWallet = async () => {
    if (!userId) return
    setLoading(true)
    setError(null)
    try {
      const { data } = await apiClient.get(`/api/v1/payments/wallet/${userId}`)
      setWallet(data.data)
    } catch {
      setError('Failed to load wallet data')
    } finally {
      setLoading(false)
    }
  }

  const fetchTransactions = async () => {
    if (!userId) return
    setTransLoading(true)
    setTransError(null)
    try {
      const { data } = await apiClient.get(`/api/v1/payments/wallet/${userId}/transactions`)
      setTransactions(data.data || [])
    } catch {
      setTransError('Failed to load transactions')
    } finally {
      setTransLoading(false)
    }
  }

  const fetchPayouts = async () => {
    if (!userId) return
    setPayoutLoading(true)
    setPayoutError(null)
    try {
      const { data } = await apiClient.get(`/api/v1/payments/payouts/${userId}/history`)
      setPayouts(data.data || [])
    } catch {
      setPayoutError('Failed to load payout history')
    } finally {
      setPayoutLoading(false)
    }
  }

  useEffect(() => {
    fetchWallet()
  }, [userId])

  useEffect(() => {
    if (activeTab === 'transactions') fetchTransactions()
    if (activeTab === 'payouts') fetchPayouts()
  }, [activeTab, userId])

  const handlePayoutSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!userId || !payoutAmount) return
    setSubmittingPayout(true)
    try {
      await apiClient.post(`/api/v1/payments/wallet/${userId}/withdraw`, {
        amount: parseFloat(payoutAmount),
        method: payoutMethod,
      })
      setPayoutSuccess(true)
      setPayoutAmount('')
      fetchWallet()
      fetchPayouts()
    } catch {
      alert('Failed to submit payout request')
    } finally {
      setSubmittingPayout(false)
    }
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: 'overview', label: 'Overview' },
    { key: 'transactions', label: 'Transactions' },
    { key: 'payouts', label: 'Payouts' },
  ]

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-5xl mx-auto px-4 sm:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-semibold text-[#EAEAEA]">Wallet</h1>
            <p className="text-sm text-[#8F8F8F] mt-1">Manage your earnings and payouts</p>
          </div>
        </div>

        <div className="flex gap-1 mb-8 p-1 rounded-xl bg-[#111] border border-white/[0.08]">
          {tabs.map(t => (
            <button
              key={t.key}
              onClick={() => setActiveTab(t.key)}
              className={`flex-1 px-4 py-2.5 rounded-lg text-sm font-medium transition-all ${
                activeTab === t.key ? 'bg-[#222] text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        <motion.div
          key={activeTab}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.15 }}
        >
          {activeTab === 'overview' && (
            <div className="space-y-6">
              {loading ? (
                <BalanceSkeleton />
              ) : error ? (
                <ErrorState message={error} onRetry={fetchWallet} />
              ) : wallet ? (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
                    <p className="text-[#8F8F8F] text-xs uppercase tracking-wider mb-2">Available Balance</p>
                    <p className="text-3xl font-bold text-[#EAEAEA]">{wallet.currency} {wallet.balance.toFixed(2)}</p>
                  </div>
                  <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
                    <p className="text-[#8F8F8F] text-xs uppercase tracking-wider mb-2">Pending</p>
                    <p className="text-3xl font-bold text-yellow-400">{wallet.currency} {wallet.pending.toFixed(2)}</p>
                  </div>
                  <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
                    <p className="text-[#8F8F8F] text-xs uppercase tracking-wider mb-2">Lifetime Earnings</p>
                    <p className="text-3xl font-bold text-green-400">{wallet.currency} {wallet.lifetime_earnings.toFixed(2)}</p>
                  </div>
                </div>
              ) : null}
            </div>
          )}

          {activeTab === 'transactions' && (
            <div>
              {transLoading ? (
                <TransactionSkeleton />
              ) : transError ? (
                <ErrorState message={transError} onRetry={fetchTransactions} />
              ) : transactions.length === 0 ? (
                <EmptyState icon="📭" title="No transactions yet" description="Your transaction history will appear here" />
              ) : (
                <div className="space-y-3">
                  {transactions.map(tx => (
                    <div key={tx.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center gap-4">
                      <div className="w-10 h-10 rounded-full bg-white/[0.04] flex items-center justify-center text-lg">
                        {TYPE_ICONS[tx.type] || '💳'}
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-[#EAEAEA] capitalize">{tx.description || tx.type.replace('_', ' ')}</p>
                        <p className="text-xs text-[#8F8F8F] mt-0.5">{new Date(tx.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</p>
                      </div>
                      <div className="text-right">
                        <p className={`text-sm font-semibold ${tx.amount >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                          {tx.amount >= 0 ? '+' : ''}{tx.amount.toFixed(2)}
                        </p>
                        <span className={`inline-block px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider ${STATUS_COLORS[tx.status] || 'text-[#8F8F8F] bg-white/[0.04]'}`}>
                          {tx.status}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'payouts' && (
            <div className="space-y-6">
              <form onSubmit={handlePayoutSubmit} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-[#EAEAEA] mb-4">Request Payout</h3>
                {payoutSuccess && (
                  <div className="mb-4 p-3 rounded-xl bg-green-400/10 border border-green-400/20 text-green-400 text-sm">
                    Payout request submitted successfully!
                  </div>
                )}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
                  <div>
                    <label className="block text-xs text-[#8F8F8F] mb-2">Amount</label>
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      value={payoutAmount}
                      onChange={e => setPayoutAmount(e.target.value)}
                      placeholder="0.00"
                      className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-[#8F8F8F] mb-2">Method</label>
                    <select
                      value={payoutMethod}
                      onChange={e => setPayoutMethod(e.target.value)}
                      className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm focus:outline-none focus:border-white/20"
                    >
                      <option value="stripe">Stripe</option>
                      <option value="paypal">PayPal</option>
                      <option value="bank">Bank Transfer</option>
                      <option value="crypto">Cryptocurrency</option>
                    </select>
                  </div>
                </div>
                <button
                  type="submit"
                  disabled={!payoutAmount || submittingPayout}
                  className="px-6 py-2.5 text-xs font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white disabled:opacity-40 transition-all"
                >
                  {submittingPayout ? 'Submitting...' : 'Request Payout'}
                </button>
              </form>

              <div>
                <h3 className="text-lg font-semibold text-[#EAEAEA] mb-4">Payout History</h3>
                {payoutLoading ? (
                  <TransactionSkeleton />
                ) : payoutError ? (
                  <ErrorState message={payoutError} onRetry={fetchPayouts} />
                ) : payouts.length === 0 ? (
                  <EmptyState icon="📤" title="No payouts yet" description="Your payout history will appear here" />
                ) : (
                  <div className="space-y-3">
                    {payouts.map(p => (
                      <div key={p.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center justify-between">
                        <div>
                          <p className="text-sm font-medium text-[#EAEAEA]">{p.method} — {p.amount.toFixed(2)}</p>
                          <p className="text-xs text-[#8F8F8F] mt-0.5">{new Date(p.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</p>
                        </div>
                        <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider ${STATUS_COLORS[p.status] || 'text-[#8F8F8F] bg-white/[0.04]'}`}>
                          {p.status}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
