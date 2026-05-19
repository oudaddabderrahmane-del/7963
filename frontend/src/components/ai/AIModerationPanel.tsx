'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { useAIStore } from '@/stores/aiStore'

export default function AIModerationPanel() {
  const { moderationResults, isModerating, moderate, batchModerateContent } = useAIStore()
  const [contentId, setContentId] = useState('')
  const [contentType, setContentType] = useState<'comment' | 'post' | 'video' | 'stream'>('comment')

  const handleModerate = async () => {
    if (!contentId) return
    await moderate(contentId, contentType)
    setContentId('')
  }

  const actionColors: Record<string, string> = {
    approved: 'text-[#EAEAEA]',
    flagged: 'text-[#8F8F8F]',
    removed: 'text-[#8F8F8F]/60',
  }

  const actionBg: Record<string, string> = {
    approved: 'bg-white/10 border border-white/10',
    flagged: 'bg-white/5 border border-white/5',
    removed: 'bg-white/[0.02] border border-white/5',
  }

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">AI Moderation</span>
      </div>

      <div className="flex gap-2 mb-4">
        <input
          type="text"
          value={contentId}
          onChange={(e) => setContentId(e.target.value)}
          placeholder="Content ID to moderate..."
          className="flex-1 px-3 py-2 bg-black border border-white/10 rounded-lg text-xs text-[#EAEAEA] focus:outline-none focus:border-white/20"
        />
        <select
          value={contentType}
          onChange={(e) => setContentType(e.target.value as any)}
          className="px-3 py-2 bg-black border border-white/10 rounded-lg text-xs text-[#EAEAEA] focus:outline-none focus:border-white/20"
        >
          <option value="comment">Comment</option>
          <option value="post">Post</option>
          <option value="video">Video</option>
          <option value="stream">Stream</option>
        </select>
        <button
          onClick={handleModerate}
          disabled={!contentId || isModerating}
          className="px-4 py-2 rounded-lg bg-white text-black text-xs font-semibold disabled:opacity-30 hover:opacity-90 transition-opacity"
        >
          {isModerating ? '...' : 'Scan'}
        </button>
      </div>

      {moderationResults.length > 0 && (
        <div className="space-y-2 max-h-64 overflow-y-auto">
          {moderationResults.map((r) => (
            <motion.div
              key={r.id}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={`rounded-xl p-3 ${actionBg[r.action] || 'bg-white/[0.02]'}`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className={`text-[10px] font-medium uppercase tracking-wider ${actionColors[r.action] || 'text-[#8F8F8F]'}`}>
                  {r.action}
                </span>
                <span className="text-[9px] text-[#8F8F8F] font-mono">{r.score.toFixed(2)}</span>
              </div>
              {r.flags.length > 0 && (
                <div className="flex flex-wrap gap-1 mt-1">
                  {r.flags.map((f) => (
                    <span key={f} className="px-1.5 py-0.5 rounded text-[9px] bg-white/[0.04] text-[#8F8F8F]">{f}</span>
                  ))}
                </div>
              )}
              {r.reason && <p className="text-[9px] text-[#8F8F8F]/70 mt-1">{r.reason}</p>}
            </motion.div>
          ))}
        </div>
      )}

      {moderationResults.length === 0 && (
        <p className="text-xs text-[#8F8F8F] text-center py-6">Enter a content ID to begin moderation</p>
      )}
    </div>
  )
}
