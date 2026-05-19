'use client'

import { motion } from 'framer-motion'
import AIModerationPanel from '@/components/ai/AIModerationPanel'
import Link from 'next/link'

export default function AIModerationPage() {
  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-4xl mx-auto px-4 py-24">
        <Link href="/ai" className="inline-flex items-center gap-2 text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><polyline points="15 18 9 12 15 6" /></svg>
          Back to AI
        </Link>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-2xl font-bold text-[#EAEAEA]">AI Moderation</h1>
          <p className="text-sm text-[#8F8F8F] mt-1">Automated content moderation, spam detection, and scam prevention</p>
        </motion.div>

        <div className="mt-8 max-w-lg">
          <AIModerationPanel />
        </div>
      </div>
    </div>
  )
}
