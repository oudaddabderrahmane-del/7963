'use client'

import Link from 'next/link'
import { motion } from 'framer-motion'
import type { AIRecommendation } from '@/lib/api/recommendations'

interface AIRecommendationProps {
  recommendations: AIRecommendation[]
  isLoading?: boolean
}

export default function AIRecommendations({ recommendations, isLoading }: AIRecommendationProps) {
  if (isLoading) {
    return (
      <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-4 h-4 rounded-full bg-white/5 animate-pulse" />
          <div className="h-4 w-32 bg-white/5 rounded animate-pulse" />
        </div>
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-16 bg-white/5 rounded-xl animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  if (recommendations.length === 0) return null

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M12 2a4 4 0 014 4c0 2-2 4-4 4s-4-2-4-4 2-4 4-4z" />
          <path d="M16 14h-8a4 4 0 00-4 4v2h16v-2a4 4 0 00-4-4z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">AI Recommendations</span>
      </div>

      <div className="space-y-2">
        {recommendations.map((rec, i) => (
          <motion.div
            key={rec.model.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.08 }}
          >
            <Link
              href={`/vehicles/${rec.model.id}`}
              className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/[0.03] transition-colors group"
            >
              <div className="w-10 h-10 rounded-lg bg-black border border-white/5 flex items-center justify-center shrink-0 text-sm text-[#EAEAEA] font-bold">
                {rec.model.model_name?.charAt(0) || '?'}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-[#EAEAEA] group-hover:text-white transition-colors truncate">
                  {rec.model.model_name}
                </p>
                <p className="text-[10px] text-[#8F8F8F] mt-0.5">{rec.score}% match</p>
              </div>
              <div className="text-right shrink-0">
                <div className="flex items-center gap-1">
                  <div className="w-12 h-1.5 bg-black rounded-full overflow-hidden">
                    <div
                      className="h-full bg-white/30 rounded-full"
                      style={{ width: `${rec.score}%` }}
                    />
                  </div>
                  <span className="text-xs font-mono text-[#8F8F8F]">{rec.score}</span>
                </div>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>

      {recommendations[0]?.reasons.length > 0 && (
        <div className="mt-3 pt-3 border-t border-white/5">
          <p className="text-[10px] text-[#8F8F8F] mb-1">Why:</p>
          <ul className="space-y-0.5">
            {recommendations[0].reasons.slice(0, 2).map((r, i) => (
              <li key={i} className="flex items-start gap-1.5 text-[10px] text-[#8F8F8F]/70">
                <span className="w-1 h-1 rounded-full bg-white/10 mt-1 shrink-0" />
                {r}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
