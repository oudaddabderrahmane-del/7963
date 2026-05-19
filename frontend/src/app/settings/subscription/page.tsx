'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import { useMonetizationStore, MEMBERSHIP_PLANS, TIER_BADGE_COLORS } from '@/stores/monetizationStore'

export default function SubscriptionPage() {
  const { tier, subscribed, unsubscribe } = useMonetizationStore()
  const currentPlan = MEMBERSHIP_PLANS.find(p => p.tier === tier)
  const colors = TIER_BADGE_COLORS[tier]

  const handleCancel = () => {
    if (confirm('Are you sure you want to cancel your subscription?')) {
      unsubscribe()
    }
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[600px] mx-auto px-4 py-12">
        <Link href="/settings" className="inline-flex items-center gap-1 text-[10px] mb-6 transition-colors" style={{ color: '#8F8F8F' }}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 18 9 12 15 6"/></svg>
          Back to Settings
        </Link>

        <motion.h1 initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="text-xl font-bold mb-6" style={{ color: '#EAEAEA' }}>
          Subscription
        </motion.h1>

        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
          className="p-6 rounded-2xl mb-4" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
        >
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-xs" style={{ color: '#8F8F8F' }}>Current Plan</p>
              <p className="text-lg font-bold mt-0.5" style={{ color: '#EAEAEA' }}>{currentPlan?.label || 'Free'}</p>
            </div>
            {tier !== 'free' && (
              <span className="px-3 py-1 rounded text-[10px] font-semibold uppercase tracking-wider"
                style={{ backgroundColor: colors.bg, color: colors.text, border: `1px solid ${colors.border}` }}
              >
                {currentPlan?.badge}
              </span>
            )}
          </div>

          {tier !== 'free' && currentPlan && (
            <div className="space-y-2 mb-4">
              <div className="flex justify-between text-sm">
                <span style={{ color: '#8F8F8F' }}>Plan price</span>
                <span className="font-mono font-semibold" style={{ color: '#EAEAEA' }}>${currentPlan.price}/{currentPlan.period === 'month' ? 'mo' : 'yr'}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span style={{ color: '#8F8F8F' }}>Status</span>
                <span className="flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: subscribed ? '#22c55e' : '#ef4444' }} />
                  <span className="font-medium" style={{ color: subscribed ? '#22c55e' : '#ef4444' }}>{subscribed ? 'Active' : 'Inactive'}</span>
                </span>
              </div>
            </div>
          )}

          <div className="space-y-2 mb-6">
            {currentPlan?.features.map((f, i) => (
              <div key={i} className="flex items-center gap-2 text-xs" style={{ color: '#8F8F8F' }}>
                <svg className="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="20 6 9 17 4 12" />
                </svg>
                {f}
              </div>
            ))}
          </div>

          <div className="flex gap-2">
            {tier === 'free' ? (
              <Link href="/pricing"
                className="flex-1 text-center py-2.5 rounded-lg text-[10px] font-semibold"
                style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
              >
                Upgrade Plan
              </Link>
            ) : (
              <>
                <Link href="/pricing"
                  className="flex-1 text-center py-2.5 rounded-lg text-[10px] font-semibold transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#EAEAEA', border: '1px solid rgba(255,255,255,0.08)' }}
                >
                  Change Plan
                </Link>
                {subscribed && (
                  <motion.button
                    whileTap={{ scale: 0.97 }}
                    onClick={handleCancel}
                    className="px-4 py-2.5 rounded-lg text-[10px] font-semibold"
                    style={{ backgroundColor: 'rgba(239,68,68,0.1)', color: '#ef4444' }}
                  >
                    Cancel
                  </motion.button>
                )}
              </>
            )}
          </div>
        </motion.div>

        {tier !== 'free' && (
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
            className="p-5 rounded-2xl" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <h3 className="text-sm font-semibold mb-3" style={{ color: '#EAEAEA' }}>Plan Features</h3>
            <div className="space-y-2">
              {currentPlan?.features.map((f, i) => (
                <div key={i} className="flex items-center gap-2 text-xs" style={{ color: '#8F8F8F' }}>
                  <svg className="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                  {f}
                </div>
              ))}
            </div>
          </motion.div>
        )}

        <div className="mt-6 text-center">
          <Link href="/settings" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
            ← Back to Settings
          </Link>
        </div>
      </div>
    </div>
  )
}
