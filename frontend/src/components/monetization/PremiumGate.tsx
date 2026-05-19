'use client'

import { ReactNode } from 'react'
import Link from 'next/link'
import { useMonetizationStore, MembershipTier, TIER_BADGE_COLORS } from '@/stores/monetizationStore'

interface PremiumGateProps {
  requiredTier: MembershipTier
  children: ReactNode
  fallback?: ReactNode
}

const TIER_ORDER: MembershipTier[] = ['free', 'rider_pro', 'company_pro', 'elite']

function tierValue(tier: MembershipTier): number {
  return TIER_ORDER.indexOf(tier)
}

export default function PremiumGate({ requiredTier, children, fallback }: PremiumGateProps) {
  const { tier } = useMonetizationStore()
  const hasAccess = tierValue(tier) >= tierValue(requiredTier)
  const colors = TIER_BADGE_COLORS[requiredTier]

  if (hasAccess) return <>{children}</>

  if (fallback) return <>{fallback}</>

  return (
    <div className="flex flex-col items-center justify-center py-12 px-4 text-center">
      <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" style={{ color: '#8F8F8F' }}>
        <rect x="3" y="11" width="18" height="11" rx="2" /><path d="M7 11V7a5 5 0 0110 0v4" />
      </svg>
      <h3 className="text-sm font-semibold mt-4" style={{ color: '#EAEAEA' }}>Premium Content</h3>
      <p className="text-xs mt-1 max-w-xs" style={{ color: '#8F8F8F' }}>
        This content requires a {requiredTier.replace('_', ' ')} plan. Upgrade to unlock.
      </p>
      <Link href="/pricing"
        className="mt-4 px-5 py-2.5 rounded-lg text-[10px] font-semibold transition-all"
        style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
      >
        Upgrade to {requiredTier === 'rider_pro' ? 'Rider Pro' : requiredTier === 'company_pro' ? 'Company Pro' : 'Elite'}
      </Link>
    </div>
  )
}
