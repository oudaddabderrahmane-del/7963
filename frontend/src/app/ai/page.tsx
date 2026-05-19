'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import AIModerationPanel from '@/components/ai/AIModerationPanel'
import AIThumbnailScorer from '@/components/ai/AIThumbnailScorer'
import AIViralityPredictor from '@/components/ai/AIViralityPredictor'
import AISponsorshipMatcher from '@/components/ai/AISponsorshipMatcher'
import AICoach from '@/components/ai/AICoach'

const AI_TOOLS = [
  { label: 'Moderation', href: '/ai/moderation', icon: '⊡', desc: 'AI content moderation' },
  { label: 'Coach', href: '/ai/coach', icon: '✦', desc: 'Personalized growth tips' },
  { label: 'SEO', href: '#', icon: '⌕', desc: 'Content optimization' },
  { label: 'Talent Scout', href: '#', icon: '◈', desc: 'Find top riders' },
]

export default function AIDashboardPage() {
  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-[1400px] mx-auto px-4 py-24">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-3xl font-bold text-[#EAEAEA]">Autonomous AI</h1>
          <p className="text-[#8F8F8F] mt-2 max-w-2xl">
            AI-powered moderation, coaching, sponsorship matching, talent scouting, and content optimization.
          </p>
        </motion.div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-8 mb-10">
          {AI_TOOLS.map((tool, i) => (
            <motion.div
              key={tool.label}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
            >
              <Link href={tool.href}
                className="block bg-[#111111] border border-white/10 rounded-2xl p-5 hover:border-white/20 transition-all hover:-translate-y-0.5"
              >
                <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center text-lg text-[#EAEAEA] mb-3">
                  {tool.icon}
                </div>
                <p className="text-sm font-medium text-[#EAEAEA]">{tool.label}</p>
                <p className="text-xs text-[#8F8F8F] mt-0.5">{tool.desc}</p>
              </Link>
            </motion.div>
          ))}
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <AIModerationPanel />
          <AIThumbnailScorer />
          <AIViralityPredictor />
          <AISponsorshipMatcher />
        </div>

        <div className="mt-6">
          <AICoach />
        </div>
      </div>
    </div>
  )
}
