'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

interface Reaction {
  emoji: string
  count: number
  active?: boolean
}

interface ChatMessageProps {
  id: string
  text: string
  userName: string
  avatar?: string
  time: string
  reactions?: Reaction[]
  attachments?: { type: 'image' | 'voice'; url: string; duration?: number }[]
  isOwn?: boolean
  onReact?: (messageId: string, emoji: string) => void
  onReply?: (messageId: string) => void
  onDelete?: (messageId: string) => void
}

const QUICK_REACTIONS = ['👍', '❤️', '😂', '😮', '🔥', '💯']

export default function ChatMessage({
  id,
  text,
  userName,
  avatar,
  time,
  reactions = [],
  attachments,
  isOwn,
  onReact,
  onReply,
  onDelete,
}: ChatMessageProps) {
  const [showReactions, setShowReactions] = useState(false)

  return (
    <div className={`group relative flex gap-2 px-3 py-2 transition-all ${isOwn ? 'flex-row-reverse' : ''}`}>
      <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
        style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
      >
        {(userName || 'U').charAt(0).toUpperCase()}
      </div>

      <div className={`flex flex-col max-w-[75%] ${isOwn ? 'items-end' : ''}`}>
        <div className="flex items-center gap-2 mb-0.5">
          <span className="text-[10px] font-medium" style={{ color: '#8F8F8F' }}>{isOwn ? 'You' : userName}</span>
          <span className="text-[8px]" style={{ color: 'rgba(255,255,255,0.2)' }}>{time}</span>
        </div>

        <div
          className="px-3 py-2 rounded-2xl text-sm leading-relaxed"
          style={{
            backgroundColor: isOwn ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.04)',
            borderBottomRightRadius: isOwn ? 4 : 12,
            borderBottomLeftRadius: isOwn ? 12 : 4,
          }}
        >
          {text}
        </div>

        {attachments?.map((att, i) => (
          <div key={i} className="mt-1">
            {att.type === 'voice' && (
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl"
                style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}
              >
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="2">
                  <path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z" />
                  <path d="M19 10v2a7 7 0 01-14 0v-2" />
                </svg>
                <div className="flex-1 h-1 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.1)' }}>
                  <div className="h-full w-1/2 rounded-full" style={{ backgroundColor: '#EAEAEA' }} />
                </div>
                <span className="text-[10px] font-mono" style={{ color: '#8F8F8F' }}>
                  {att.duration ? `${Math.floor(att.duration / 60)}:${(att.duration % 60).toString().padStart(2, '0')}` : ''}
                </span>
              </div>
            )}
          </div>
        ))}

        {reactions.length > 0 && (
          <div className="flex gap-1 mt-1">
            {reactions.map((r, i) => (
              <span
                key={i}
                className={`text-xs px-1.5 py-0.5 rounded-full`}
                style={{
                  backgroundColor: r.active ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.04)',
                  boxShadow: r.active ? '0 0 0 1px rgba(255,255,255,0.15)' : 'none',
                }}
              >
                {r.emoji} {r.count > 1 && <span className="text-[10px] font-mono">{r.count}</span>}
              </span>
            ))}
          </div>
        )}

        <div className="flex items-center gap-2 mt-0.5 opacity-0 group-hover:opacity-100 transition-opacity">
          <button onClick={() => setShowReactions(!showReactions)}
            className="p-1 rounded transition-all hover:bg-white/10"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="2">
              <circle cx="12" cy="12" r="10" /><path d="M8 14s1.5 2 4 2 4-2 4-2" /><line x1="9" y1="9" x2="9.01" y2="9" /><line x1="15" y1="9" x2="15.01" y2="9" />
            </svg>
          </button>
          <button onClick={() => onReply?.(id)}
            className="p-1 rounded transition-all hover:bg-white/10"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="2">
              <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
            </svg>
          </button>
          {isOwn && (
            <button onClick={() => onDelete?.(id)}
              className="p-1 rounded transition-all hover:bg-white/10"
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="2">
                <polyline points="3 6 5 6 21 6" /><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2" />
              </svg>
            </button>
          )}
        </div>

        <AnimatePresence>
          {showReactions && (
            <motion.div
              initial={{ opacity: 0, y: 5 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 5 }}
              className="flex gap-1 mt-1 p-1 rounded-xl"
              style={{ backgroundColor: 'rgba(255,255,255,0.06)' }}
            >
              {QUICK_REACTIONS.map(emoji => (
                <button
                  key={emoji}
                  onClick={() => { onReact?.(id, emoji); setShowReactions(false) }}
                  className="text-sm px-1 py-0.5 rounded transition-all hover:bg-white/10"
                >
                  {emoji}
                </button>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
