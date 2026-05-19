'use client'

import { useState, useEffect } from 'react'
import { useWalletStore } from '@/stores/walletStore'
import { motion } from 'framer-motion'

const METHODS = [
  { value: 'stripe', label: 'Stripe', icon: 'S' },
  { value: 'paypal', label: 'PayPal', icon: 'P' },
  { value: 'bank', label: 'Bank Transfer', icon: 'B' },
  { value: 'crypto', label: 'Crypto Wallet', icon: 'C' },
] as const

export default function WithdrawForm({ onClose }: { onClose?: () => void }) {
  const { balance, isWithdrawing, withdraw, fetchPayoutMethods, payoutMethods } = useWalletStore()
  const [amount, setAmount] = useState('')
  const [method, setMethod] = useState<'stripe' | 'paypal' | 'bank' | 'crypto'>('stripe')
  const [accountDetails, setAccountDetails] = useState('')
  const [success, setSuccess] = useState(false)

  useEffect(() => { fetchPayoutMethods() }, [fetchPayoutMethods])

  const maxWithdraw = balance ? balance.balance : 0
  const amountNum = parseFloat(amount) || 0
  const isValid = amountNum >= 1 && amountNum <= maxWithdraw && accountDetails.length >= 3

  const handleSubmit = async () => {
    if (!isValid) return
    const ok = await withdraw({ amount: amountNum, method, account_details: accountDetails })
    if (ok) {
      setSuccess(true)
      setAmount('')
      setAccountDetails('')
      setTimeout(() => { setSuccess(false); onClose?.() }, 2000)
    }
  }

  const quickAmounts = [10, 25, 50, 100, 250, 500]
    .filter((a) => a <= maxWithdraw)

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
      <h3 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Withdraw Funds</h3>

      {success ? (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
          <div className="flex flex-col items-center py-8">
            <div className="w-12 h-12 rounded-full bg-white/10 flex items-center justify-center mb-3">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="2">
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </div>
            <p className="text-sm text-[#EAEAEA] font-medium">Withdrawal submitted</p>
            <p className="text-xs text-[#8F8F8F] mt-1">Funds will arrive within 3-5 business days</p>
          </div>
        </motion.div>
      ) : (
        <div className="space-y-4">
          <div>
            <p className="text-xs text-[#8F8F8F] mb-2">
              Available: ${maxWithdraw.toFixed(2)}
            </p>
            <div className="relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-[#8F8F8F] text-sm">$</span>
              <input
                type="number"
                min={1}
                max={maxWithdraw}
                step={0.01}
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                placeholder="0.00"
                className="w-full pl-8 pr-4 py-3 bg-black border border-white/10 rounded-xl text-[#EAEAEA] text-lg font-mono focus:outline-none focus:border-white/20"
              />
            </div>
            {quickAmounts.length > 0 && (
              <div className="flex gap-2 mt-2 flex-wrap">
                {quickAmounts.map((a) => (
                  <button
                    key={a}
                    onClick={() => setAmount(a.toString())}
                    className={`px-3 py-1 rounded-lg text-xs font-mono transition-colors ${
                      amountNum === a
                        ? 'bg-white text-black'
                        : 'bg-white/5 text-[#8F8F8F] hover:text-[#EAEAEA]'
                    }`}
                  >
                    ${a}
                  </button>
                ))}
              </div>
            )}
          </div>

          <div>
            <p className="text-xs text-[#8F8F8F] mb-2">Payout Method</p>
            <div className="grid grid-cols-4 gap-2">
              {METHODS.map((m) => (
                <button
                  key={m.value}
                  onClick={() => setMethod(m.value)}
                  className={`py-2 rounded-xl text-xs font-medium transition-all ${
                    method === m.value
                      ? 'bg-white/10 border border-white/20 text-[#EAEAEA]'
                      : 'bg-black border border-white/5 text-[#8F8F8F] hover:text-[#EAEAEA]'
                  }`}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>

          <div>
            <p className="text-xs text-[#8F8F8F] mb-2">Account Details</p>
            <input
              type="text"
              value={accountDetails}
              onChange={(e) => setAccountDetails(e.target.value)}
              placeholder={method === 'crypto' ? 'Wallet address' : method === 'paypal' ? 'Email address' : 'Account number'}
              className="w-full px-4 py-3 bg-black border border-white/10 rounded-xl text-[#EAEAEA] text-sm focus:outline-none focus:border-white/20"
            />
          </div>

          <button
            onClick={handleSubmit}
            disabled={!isValid || isWithdrawing}
            className="w-full py-3 rounded-xl bg-white text-black text-sm font-semibold disabled:opacity-20 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
          >
            {isWithdrawing ? 'Processing...' : `Withdraw $${amountNum.toFixed(2)}`}
          </button>
        </div>
      )}
    </div>
  )
}
