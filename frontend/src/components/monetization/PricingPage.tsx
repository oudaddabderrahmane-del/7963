'use client'

import { motion } from 'framer-motion'
import { MEMBERSHIP_PLANS } from '@/stores/monetizationStore'
import MembershipTierCard from './MembershipTierCard'

export default function PricingPage() {
  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1000px] mx-auto px-4 py-12">
        <div className="text-center mb-10">
          <h1 className="text-2xl font-black" style={{ color: '#EAEAEA' }}>Choose Your Plan</h1>
          <p className="text-sm mt-2" style={{ color: '#8F8F8F' }}>Unlock premium features for creators, companies, and enthusiasts</p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
          {MEMBERSHIP_PLANS.map((plan, i) => (
            <MembershipTierCard
              key={plan.tier}
              plan={plan}
              featured={plan.tier === 'company_pro'}
            />
          ))}
        </div>

        <div className="mt-12 p-6 rounded-2xl text-center" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}>
          <p className="text-sm font-medium" style={{ color: '#EAEAEA' }}>All plans include platform access</p>
          <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>Cancel anytime. Upgrade/downgrade instantly.</p>
        </div>
      </div>
    </div>
  )
}
