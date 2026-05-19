'use client'

import { useEffect } from 'react'
import { useWalletStore } from '@/stores/walletStore'
import { motion } from 'framer-motion'
import Link from 'next/link'
import WalletCard from '@/components/creator/WalletCard'
import WithdrawForm from '@/components/creator/WithdrawForm'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function WalletPage() {
  const { transactions, totalTransactions, isLoading, fetchTransactions } = useWalletStore()

  useEffect(() => { fetchTransactions() }, [fetchTransactions])

  const formatUSD = (n: number) =>
    new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(n)

  const statusColors: Record<string, string> = {
    completed: 'text-[#EAEAEA]',
    pending: 'text-[#8F8F8F]',
    failed: 'text-[#8F8F8F]',
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#EAEAEA]">Wallet</h1>
        <p className="text-sm text-[#8F8F8F] mt-1">Manage your earnings and payouts</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <WalletCard />
        <WithdrawForm />
      </div>

      <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider">Recent Transactions</h3>
          <Link href="/dashboard/user/rider/transactions" className="text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">
            View All
          </Link>
        </div>

        {isLoading ? (
          <LoadingShimmer count={4} />
        ) : transactions.length === 0 ? (
          <div className="py-8 text-center">
            <p className="text-sm text-[#8F8F8F]">No transactions yet</p>
            <p className="text-xs text-[#8F8F8F]/60 mt-1">Earnings from tips, subscriptions, and gifts will appear here</p>
          </div>
        ) : (
          <div className="space-y-2">
            {transactions.slice(0, 5).map((tx, i) => (
              <motion.div
                key={tx.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center justify-between py-3 border-b border-white/5 last:border-0"
              >
                <div className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    tx.type === 'withdrawal' ? 'bg-white/5' : 'bg-white/10'
                  }`}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="1.5">
                      {tx.type === 'withdrawal' ? (
                        <polyline points="17 1 21 5 17 9" />
                      ) : (
                        <polyline points="7 17 3 13 7 9" />
                      )}
                      <line x1="21" y1="12" x2="3" y2="12" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-sm text-[#EAEAEA] capitalize">{tx.description || tx.type.replace('_', ' ')}</p>
                    <p className={`text-xs ${statusColors[tx.status] || 'text-[#8F8F8F]'}`}>{tx.status}</p>
                  </div>
                </div>
                <span className={`text-sm font-mono ${
                  tx.type === 'withdrawal' ? 'text-[#8F8F8F]' : 'text-[#EAEAEA]'
                }`}>
                  {tx.type === 'withdrawal' ? '-' : '+'}{formatUSD(tx.amount)}
                </span>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  )
}
