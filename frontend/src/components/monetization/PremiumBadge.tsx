'use client'

import { MembershipTier, TIER_BADGE_COLORS } from '@/stores/monetizationStore'

interface PremiumBadgeProps {
  tier: MembershipTier
  size?: 'sm' | 'md' | 'lg'
  iconOnly?: boolean
}

const LABELS: Record<MembershipTier, string> = {
  free: 'Free',
  rider_pro: 'Rider Pro',
  company_pro: 'Company Pro',
  elite: 'Elite',
}

const ICONS: Record<MembershipTier, string> = {
  free: '',
  rider_pro: 'M13 10V3L4 14h7v7l9-11h-7z',
  company_pro: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z',
  elite: 'M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z',
}

const SIZES = {
  sm: { px: '6px', py: '2px', fontSize: '8px', gap: '3px', iconSize: 10 },
  md: { px: '8px', py: '3px', fontSize: '9px', gap: '4px', iconSize: 12 },
  lg: { px: '10px', py: '4px', fontSize: '10px', gap: '5px', iconSize: 14 },
}

export default function PremiumBadge({ tier, size = 'md', iconOnly }: PremiumBadgeProps) {
  if (tier === 'free') return null

  const colors = TIER_BADGE_COLORS[tier]
  const s = SIZES[size]
  const icon = ICONS[tier]

  return (
    <span
      className="inline-flex items-center font-semibold uppercase tracking-wider"
      style={{
        padding: `${s.py} ${s.px}`,
        fontSize: s.fontSize,
        gap: s.gap,
        borderRadius: 6,
        backgroundColor: colors.bg,
        color: colors.text,
        border: `1px solid ${colors.border}`,
      }}
    >
      {icon && (
        <svg width={s.iconSize} height={s.iconSize} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
          <path d={icon} />
        </svg>
      )}
      {!iconOnly && LABELS[tier]}
    </span>
  )
}
