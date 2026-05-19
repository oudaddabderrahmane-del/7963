'use client'

import { motion } from 'framer-motion'
import EarningsChart from '@/components/creator/EarningsChart'
import WalletCard from '@/components/creator/WalletCard'
import Link from 'next/link'

export default function EarningsPage() {
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#EAEAEA]">Earnings Dashboard</h1>
        <p className="text-sm text-[#8F8F8F] mt-1">Track your revenue across all sources</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <WalletCard />
        <Link href="/dashboard/user/rider/wallet">
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-6 h-full hover:border-white/20 transition-colors">
            <p className="text-xs text-[#8F8F8F] uppercase tracking-wider mb-2">Withdraw</p>
            <p className="text-sm text-[#EAEAEA]">Transfer to bank, PayPal, or crypto</p>
          </div>
        </Link>
        <Link href="/dashboard/user/rider/transactions">
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-6 h-full hover:border-white/20 transition-colors">
            <p className="text-xs text-[#8F8F8F] uppercase tracking-wider mb-2">Transactions</p>
            <p className="text-sm text-[#EAEAEA]">Full history of all payments</p>
          </div>
        </Link>
      </div>

      <EarningsChart />

      <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
        <h3 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Revenue Sources</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Tips', icon: '∑', desc: 'One-time payments from fans' },
            { label: 'Subscriptions', icon: '⊚', desc: 'Monthly recurring revenue' },
            { label: 'Super Chat', icon: '⊡', desc: 'Live stream donations' },
            { label: 'Gifts', icon: '⊠', desc: 'Virtual gift purchases' },
          ].map((source) => (
            <div key={source.label} className="bg-black border border-white/5 rounded-xl p-4 text-center">
              <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center mx-auto mb-2">
                <span className="text-lg text-[#EAEAEA]">{source.icon}</span>
              </div>
              <p className="text-sm font-medium text-[#EAEAEA]">{source.label}</p>
              <p className="text-[10px] text-[#8F8F8F] mt-1 leading-relaxed">{source.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </motion.div>
  )
}
