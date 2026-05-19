'use client'

import { useEffect } from 'react'
import { motion } from 'framer-motion'
import { useAIStore } from '@/stores/aiStore'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function AICoach() {
  const { coachingTips, isLoadingTips, fetchCoachingTips } = useAIStore()

  useEffect(() => { fetchCoachingTips() }, [fetchCoachingTips])

  const categoryLabels: Record<string, string> = {
    content: 'Content',
    engagement: 'Engagement',
    growth: 'Growth',
    technical: 'Technical',
  }

  if (isLoadingTips) {
    return (
      <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
        <LoadingShimmer count={3} />
      </div>
    )
  }

  if (coachingTips.length === 0) return null

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M12 2a4 4 0 014 4c0 2-2 4-4 4s-4-2-4-4 2-4 4-4z" />
          <path d="M16 14h-8a4 4 0 00-4 4v2h16v-2a4 4 0 00-4-4z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">AI Coach</span>
      </div>

      <div className="space-y-3">
        {coachingTips.slice(0, 4).map((tip, i) => (
          <motion.div
            key={tip.title}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.08 }}
            className="p-3 rounded-xl bg-black border border-white/5"
          >
            <div className="flex items-start justify-between mb-1">
              <div>
                <span className="text-[9px] uppercase tracking-wider text-[#8F8F8F]">
                  {categoryLabels[tip.category] || tip.category}
                </span>
                <p className="text-sm font-medium text-[#EAEAEA] mt-0.5">{tip.title}</p>
              </div>
              <div className="flex items-center gap-1 shrink-0">
                <div className="w-12 h-1.5 bg-black rounded-full overflow-hidden">
                  <div className="h-full bg-white/30 rounded-full" style={{ width: `${tip.impact}%` }} />
                </div>
                <span className="text-[9px] font-mono text-[#8F8F8F]">{tip.impact}</span>
              </div>
            </div>
            <p className="text-xs text-[#8F8F8F]/70">{tip.description}</p>
            {tip.action_url && (
              <a href={tip.action_url} className="inline-block mt-2 text-[10px] text-[#EAEAEA] hover:underline">
                Take action →
              </a>
            )}
          </motion.div>
        ))}
      </div>
    </div>
  )
}
