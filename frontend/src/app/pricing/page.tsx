'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import { MEMBERSHIP_PLANS } from '@/stores/monetizationStore'
import MembershipTierCard from '@/components/monetization/MembershipTierCard'

export default function PricingPage() {
  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1000px] mx-auto px-4 py-12">
        <div className="text-center mb-10">
          <motion.h1 initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="text-2xl font-black" style={{ color: '#EAEAEA' }}>
            Choose Your Plan
          </motion.h1>
          <motion.p initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }} className="text-sm mt-2" style={{ color: '#8F8F8F' }}>
            Unlock premium features for creators, companies, and enthusiasts
          </motion.p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
          {MEMBERSHIP_PLANS.map((plan, i) => (
            <motion.div key={plan.tier} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
              <MembershipTierCard plan={plan} featured={plan.tier === 'company_pro'} />
            </motion.div>
          ))}
        </div>

        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}
          className="mt-12 p-6 rounded-2xl text-center" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
        >
          <p className="text-sm font-medium" style={{ color: '#EAEAEA' }}>All plans include platform access</p>
          <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>Cancel anytime. Upgrade/downgrade instantly.</p>
          <Link href="/" className="inline-block mt-4 text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
            ← Back to home
          </Link>
        </motion.div>
      </div>
    </div>
  )
}
