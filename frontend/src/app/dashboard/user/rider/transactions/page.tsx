'use client'

import { useEffect } from 'react'
import { useWalletStore } from '@/stores/walletStore'
import { motion } from 'framer-motion'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function TransactionsPage() {
  const { transactions, totalTransactions, isLoading, fetchTransactions } = useWalletStore()

  useEffect(() => { fetchTransactions() }, [fetchTransactions])

  const formatUSD = (n: number) =>
    new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(n)

  const typeIcons: Record<string, string> = {
    tip: '∑',
    subscription: '⊚',
    super_chat: '⊡',
    gift: '⊠',
    withdrawal: '⊟',
    payout: '⊞',
  }

  const statusColors: Record<string, string> = {
    completed: 'text-[#EAEAEA]',
    pending: 'text-[#8F8F8F]',
    failed: 'text-[#8F8F8F]/60',
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#EAEAEA]">Transactions</h1>
        <p className="text-sm text-[#8F8F8F] mt-1">{totalTransactions} total transactions</p>
      </div>

      <div className="bg-[#111111] border border-white/10 rounded-2xl overflow-hidden">
        {isLoading ? (
          <div className="p-6"><LoadingShimmer count={8} /></div>
        ) : transactions.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-sm text-[#8F8F8F]">No transactions yet</p>
          </div>
        ) : (
          <div className="divide-y divide-white/5">
            {transactions.map((tx, i) => (
              <motion.div
                key={tx.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: i * 0.03 }}
                className="flex items-center justify-between px-6 py-4 hover:bg-white/[0.02] transition-colors"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center text-lg text-[#EAEAEA]">
                    {typeIcons[tx.type] || '⊡'}
                  </div>
                  <div>
                    <p className="text-sm text-[#EAEAEA] capitalize">{tx.description || tx.type.replace('_', ' ')}</p>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className={`text-xs ${statusColors[tx.status]}`}>{tx.status}</span>
                      <span className="text-xs text-[#8F8F8F]/40">•</span>
                      <span className="text-xs text-[#8F8F8F]">{new Date(tx.created_at).toLocaleDateString()}</span>
                    </div>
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
