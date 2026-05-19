'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { useAIStore } from '@/stores/aiStore'

export default function AIViralityPredictor() {
  const { viralityPrediction, predictVirality } = useAIStore()
  const [contentId, setContentId] = useState('')

  const handlePredict = () => {
    if (!contentId) return
    predictVirality(contentId)
  }

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">Virality Predictor</span>
      </div>

      <div className="flex gap-2 mb-4">
        <input
          type="text"
          value={contentId}
          onChange={(e) => setContentId(e.target.value)}
          placeholder="Content ID..."
          className="flex-1 px-3 py-2 bg-black border border-white/10 rounded-lg text-xs text-[#EAEAEA] focus:outline-none focus:border-white/20"
        />
        <button
          onClick={handlePredict}
          disabled={!contentId}
          className="px-4 py-2 rounded-lg bg-white text-black text-xs font-semibold disabled:opacity-30 hover:opacity-90 transition-opacity"
        >
          Predict
        </button>
      </div>

      {viralityPrediction && (
        <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-3">
          <div className="flex items-center gap-3">
            <div className="flex-1 h-2 bg-black rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${viralityPrediction.score}%` }}
                transition={{ duration: 0.5 }}
                className="h-full bg-white/30 rounded-full"
              />
            </div>
            <span className="text-lg font-bold font-mono text-[#EAEAEA]">{viralityPrediction.score}/100</span>
          </div>

          <div className="grid grid-cols-3 gap-2">
            <div className="bg-black rounded-lg p-2 text-center">
              <p className="text-[9px] text-[#8F8F8F]">7-day views</p>
              <p className="text-sm font-mono font-semibold text-[#EAEAEA]">{viralityPrediction.estimated_views_7d.toLocaleString()}</p>
            </div>
            <div className="bg-black rounded-lg p-2 text-center">
              <p className="text-[9px] text-[#8F8F8F]">30-day views</p>
              <p className="text-sm font-mono font-semibold text-[#EAEAEA]">{viralityPrediction.estimated_views_30d.toLocaleString()}</p>
            </div>
            <div className="bg-black rounded-lg p-2 text-center">
              <p className="text-[9px] text-[#8F8F8F]">Confidence</p>
              <p className="text-sm font-mono font-semibold text-[#EAEAEA]">{(viralityPrediction.confidence * 100).toFixed(0)}%</p>
            </div>
          </div>

          {viralityPrediction.factors.length > 0 && (
            <div className="pt-2 border-t border-white/5">
              <p className="text-[9px] text-[#8F8F8F] uppercase tracking-wider mb-1">Key Factors</p>
              <div className="space-y-1">
                {viralityPrediction.factors.map((f) => (
                  <div key={f.name} className="flex items-center gap-2">
                    <span className="text-[10px] text-[#8F8F8F] flex-1">{f.name}</span>
                    <div className="w-16 h-1 bg-black rounded-full overflow-hidden">
                      <div className="h-full bg-white/20 rounded-full" style={{ width: `${f.impact * 100}%` }} />
                    </div>
                    <span className="text-[9px] font-mono text-[#8F8F8F]">{(f.impact * 100).toFixed(0)}%</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </motion.div>
      )}

      {!viralityPrediction && (
        <p className="text-xs text-[#8F8F8F] text-center py-6">Enter a content ID to predict virality</p>
      )}
    </div>
  )
}
