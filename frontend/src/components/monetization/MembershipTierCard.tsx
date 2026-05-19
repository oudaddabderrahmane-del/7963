'use client'

import { motion } from 'framer-motion'
import { MembershipPlan, MembershipTier, TIER_BADGE_COLORS, useMonetizationStore } from '@/stores/monetizationStore'
import SubscribeButton from './SubscribeButton'

interface MembershipTierCardProps {
  plan: MembershipPlan
  featured?: boolean
}

export default function MembershipTierCard({ plan, featured }: MembershipTierCardProps) {
  const { tier } = useMonetizationStore()
  const colors = TIER_BADGE_COLORS[plan.tier]
  const isCurrent = tier === plan.tier

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="relative p-6 rounded-2xl flex flex-col"
      style={{
        backgroundColor: featured ? '#151515' : '#111111',
        border: `1px solid ${featured ? 'rgba(255,255,255,0.15)' : 'rgba(255,255,255,0.08)'}`,
      }}
    >
      {featured && (
        <div className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-3 py-1 rounded-full text-[8px] font-semibold uppercase tracking-wider"
          style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
        >
          Most Popular
        </div>
      )}

      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-bold" style={{ color: '#EAEAEA' }}>{plan.label}</h3>
          {plan.tier !== 'free' && (
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-2xl font-bold font-mono" style={{ color: '#EAEAEA' }}>${plan.price}</span>
              <span className="text-[10px]" style={{ color: '#8F8F8F' }}>/{plan.period === 'month' ? 'mo' : 'yr'}</span>
            </div>
          )}
        </div>
        {plan.tier !== 'free' && (
          <span
            className="px-2 py-1 rounded text-[8px] font-semibold uppercase tracking-wider"
            style={{ backgroundColor: colors.bg, color: colors.text, border: `1px solid ${colors.border}` }}
          >
            {plan.badge}
          </span>
        )}
      </div>

      <ul className="space-y-2.5 mb-6 flex-1">
        {plan.features.map((f, i) => (
          <li key={i} className="flex items-start gap-2 text-xs" style={{ color: '#8F8F8F' }}>
            <svg className="w-3.5 h-3.5 mt-0.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            {f}
          </li>
        ))}
      </ul>

      {plan.tier !== 'free' && (
        <div className="mt-auto">
          {isCurrent ? (
            <span className="block text-center text-[10px] font-medium py-2 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}>
              Current Plan
            </span>
          ) : (
            <SubscribeButton tier={plan.tier as MembershipTier} label={`Subscribe $${plan.price}/mo`} />
          )}
        </div>
      )}
    </motion.div>
  )
}
