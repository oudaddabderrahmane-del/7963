'use client'

import { motion } from 'framer-motion'

interface AIMatchCardProps {
  score: number | null
  reasoning: string[]
  isLoading?: boolean
}

export default function AIMatchCard({ score, reasoning, isLoading }: AIMatchCardProps) {
  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M12 2a4 4 0 014 4c0 2-2 4-4 4s-4-2-4-4 2-4 4-4z" />
          <path d="M16 14h-8a4 4 0 00-4 4v2h16v-2a4 4 0 00-4-4z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">AI Match Assessment</span>
      </div>

      {isLoading ? (
        <div className="space-y-2">
          <div className="h-3 bg-white/5 rounded-full animate-pulse" />
          <div className="h-3 bg-white/5 rounded-full w-3/4 animate-pulse" />
        </div>
      ) : score !== null ? (
        <div className="space-y-3">
          <div className="flex items-center gap-3">
            <div className="flex-1 h-2 bg-black rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${score}%` }}
                transition={{ duration: 0.8, ease: 'easeOut' }}
                className="h-full bg-white/30 rounded-full"
              />
            </div>
            <span className="text-lg font-bold text-[#EAEAEA] font-mono">{score}%</span>
          </div>

          {reasoning.length > 0 && (
            <ul className="space-y-1.5">
              {reasoning.map((r, i) => (
                <li key={i} className="flex items-start gap-2 text-xs text-[#8F8F8F]">
                  <span className="w-1 h-1 rounded-full bg-white/20 mt-1.5 shrink-0" />
                  {r}
                </li>
              ))}
            </ul>
          )}
        </div>
      ) : (
        <p className="text-sm text-[#8F8F8F]">Apply to see your AI match score</p>
      )}
    </div>
  )
}
