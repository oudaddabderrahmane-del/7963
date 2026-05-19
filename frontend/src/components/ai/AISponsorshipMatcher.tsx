'use client'

import { useEffect } from 'react'
import { motion } from 'framer-motion'
import { useAIStore } from '@/stores/aiStore'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function AISponsorshipMatcher() {
  const { sponsorshipMatches, fetchSponsorships } = useAIStore()

  useEffect(() => { fetchSponsorships('me') }, [fetchSponsorships])

  if (sponsorshipMatches.length === 0) {
    return (
      <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
        <div className="flex items-center gap-2 mb-4">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
          </svg>
          <span className="text-sm font-medium text-[#EAEAEA]">AI Sponsorship Matcher</span>
        </div>
        <p className="text-xs text-[#8F8F8F] text-center py-4">No sponsorship matches found</p>
      </div>
    )
  }

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">AI Sponsorship Matcher</span>
      </div>

      <div className="space-y-3">
        {sponsorshipMatches.slice(0, 5).map((match, i) => (
          <motion.div
            key={match.brand_id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06 }}
            className="p-3 rounded-xl bg-black border border-white/5"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm font-medium text-[#EAEAEA]">{match.brand_name}</p>
              <div className="flex items-center gap-1">
                <span className="text-xs font-mono text-[#EAEAEA]">{match.relevance_score}%</span>
              </div>
            </div>
            <div className="flex items-center gap-3 text-[10px] text-[#8F8F8F] mb-2">
              <span>Audience overlap: {match.audience_overlap}%</span>
              <span>Est. ${match.estimated_value.toLocaleString()}</span>
            </div>
            <div className="flex-1 h-1.5 bg-black rounded-full overflow-hidden mb-2">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${match.relevance_score}%` }}
                transition={{ duration: 0.5, delay: i * 0.06 }}
                className="h-full bg-white/25 rounded-full"
              />
            </div>
            {match.reasons.length > 0 && (
              <div className="flex flex-wrap gap-1">
                {match.reasons.slice(0, 2).map((r) => (
                  <span key={r} className="px-1.5 py-0.5 rounded text-[9px] bg-white/[0.03] text-[#8F8F8F]">{r}</span>
                ))}
              </div>
            )}
          </motion.div>
        ))}
      </div>
    </div>
  )
}
