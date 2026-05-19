'use client'

import { useEffect } from 'react'
import { useWalletStore } from '@/stores/walletStore'
import { motion } from 'framer-motion'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function WalletCard() {
  const { balance, isLoading, fetchBalance } = useWalletStore()

  useEffect(() => { fetchBalance() }, [fetchBalance])

  if (isLoading && !balance) {
    return <LoadingShimmer count={1} />
  }

  const formatUSD = (n: number) =>
    new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(n)

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-sm font-medium text-[#8F8F8F] uppercase tracking-wider">Wallet Balance</h3>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <rect x="1" y="5" width="22" height="14" rx="3" />
          <circle cx="12" cy="12" r="2" />
        </svg>
      </div>

      {balance ? (
        <div className="space-y-4">
          <div>
            <p className="text-3xl font-bold text-[#EAEAEA] font-mono">{formatUSD(balance.balance)}</p>
            <p className="text-xs text-[#8F8F8F] mt-1">{balance.currency}</p>
          </div>

          <div className="grid grid-cols-2 gap-4 pt-4 border-t border-white/10">
            <div>
              <p className="text-xs text-[#8F8F8F]">Pending</p>
              <p className="text-lg font-semibold text-[#EAEAEA] font-mono">{formatUSD(balance.pending)}</p>
            </div>
            <div>
              <p className="text-xs text-[#8F8F8F]">Lifetime</p>
              <p className="text-lg font-semibold text-[#EAEAEA] font-mono">{formatUSD(balance.lifetime_earnings)}</p>
            </div>
          </div>
        </div>
      ) : (
        <p className="text-sm text-[#8F8F8F]">Unable to load balance</p>
      )}
    </div>
  )
}
