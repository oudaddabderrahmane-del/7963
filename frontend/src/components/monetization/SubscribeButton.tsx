'use client'

import { motion } from 'framer-motion'
import { useMonetizationStore, MEMBERSHIP_PLANS, MembershipTier } from '@/stores/monetizationStore'

interface SubscribeButtonProps {
  tier: MembershipTier
  creatorId?: string
  label?: string
  variant?: 'primary' | 'outline'
  onSubscribe?: () => void
}

export default function SubscribeButton({
  tier,
  creatorId,
  label,
  variant = 'primary',
}: SubscribeButtonProps) {
  const { subscribed, subscribe, unsubscribe } = useMonetizationStore()
  const plan = MEMBERSHIP_PLANS.find(p => p.tier === tier)
  const isSubscribed = subscribed && tier !== 'free'

  if (!plan || tier === 'free') return null

  const handleClick = () => {
    if (isSubscribed) {
      unsubscribe()
    } else {
      subscribe()
    }
  }

  const isPrimary = variant === 'primary'

  return (
    <motion.button
      whileTap={{ scale: 0.97 }}
      onClick={handleClick}
      className="flex items-center gap-2 px-4 py-2 rounded-lg text-[10px] font-semibold transition-all"
      style={{
        backgroundColor: isPrimary ? (isSubscribed ? 'rgba(255,255,255,0.06)' : '#EAEAEA') : 'transparent',
        color: isPrimary ? (isSubscribed ? '#8F8F8F' : '#090909') : '#EAEAEA',
        border: isPrimary ? 'none' : '1px solid rgba(255,255,255,0.12)',
      }}
    >
      {isSubscribed ? (
        <>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="20 6 9 17 4 12" />
          </svg>
          Subscribed
        </>
      ) : (
        <>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 5v14M5 12h14" />
          </svg>
          {label || `Subscribe $${plan.price}/${plan.period === 'month' ? 'mo' : 'yr'}`}
        </>
      )}
    </motion.button>
  )
}
