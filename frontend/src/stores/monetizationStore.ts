import { create } from 'zustand'

export type MembershipTier = 'free' | 'rider_pro' | 'company_pro' | 'elite'

export interface MembershipPlan {
  tier: MembershipTier
  label: string
  price: number
  period: 'month' | 'year'
  features: string[]
  badge: string
}

export const MEMBERSHIP_PLANS: MembershipPlan[] = [
  {
    tier: 'free',
    label: 'Free',
    price: 0,
    period: 'month',
    features: [
      'Browse platform',
      'Watch videos',
      'Basic search',
      'Create account',
    ],
    badge: 'FREE',
  },
  {
    tier: 'rider_pro',
    label: 'Rider Pro',
    price: 9.99,
    period: 'month',
    features: [
      'All Free features',
      'Priority support',
      'Analytics dashboard',
      'Content scheduling',
      'Custom profile',
      'Boost eligibility',
    ],
    badge: 'RIDER PRO',
  },
  {
    tier: 'company_pro',
    label: 'Company Pro',
    price: 29.99,
    period: 'month',
    features: [
      'All Rider Pro features',
      'Verified badge',
      'Priority ranking',
      'AI talent scouting',
      'Recruitment access',
      'Featured profile',
      'Analytics premium',
    ],
    badge: 'COMPANY PRO',
  },
  {
    tier: 'elite',
    label: 'Elite',
    price: 99.99,
    period: 'month',
    features: [
      'All Company Pro features',
      'Everything unlocked',
      'API access',
      'White-label options',
      'Dedicated manager',
      'Early access',
    ],
    badge: 'ELITE',
  },
]

export const TIER_BADGE_COLORS: Record<MembershipTier, { bg: string; text: string; border: string }> = {
  free: { bg: 'rgba(255,255,255,0.04)', text: '#8F8F8F', border: 'rgba(255,255,255,0.06)' },
  rider_pro: { bg: 'rgba(255,255,255,0.06)', text: '#EAEAEA', border: 'rgba(255,255,255,0.12)' },
  company_pro: { bg: 'rgba(255,255,255,0.08)', text: '#EAEAEA', border: 'rgba(255,255,255,0.15)' },
  elite: { bg: 'rgba(255,255,255,0.1)', text: '#EAEAEA', border: '#EAEAEA' },
}

interface MonetizationState {
  tier: MembershipTier
  subscribed: boolean
  tips: number
  subscriptionEnds: string | null
  setTier: (tier: MembershipTier) => void
  subscribe: () => void
  unsubscribe: () => void
  addTip: (amount: number) => void
}

const getStored = <T,>(key: string, fallback: T): T => {
  if (typeof window === 'undefined') return fallback
  try {
    const val = localStorage.getItem(key)
    return val ? JSON.parse(val) : fallback
  } catch { return fallback }
}

export const useMonetizationStore = create<MonetizationState>((set) => ({
  tier: getStored<MembershipTier>('membership_tier', 'free'),
  subscribed: getStored<boolean>('membership_subscribed', false),
  tips: getStored<number>('membership_tips', 0),
  subscriptionEnds: getStored<string | null>('membership_ends', null),

  setTier: (tier) => {
    localStorage.setItem('membership_tier', JSON.stringify(tier))
    set({ tier })
  },

  subscribe: () => {
    localStorage.setItem('membership_subscribed', JSON.stringify(true))
    set({ subscribed: true })
  },

  unsubscribe: () => {
    localStorage.setItem('membership_subscribed', JSON.stringify(false))
    set({ subscribed: false })
  },

  addTip: (amount) => {
    const newTotal = getStored<number>('membership_tips', 0) + amount
    localStorage.setItem('membership_tips', JSON.stringify(newTotal))
    set({ tips: newTotal })
  },
}))
