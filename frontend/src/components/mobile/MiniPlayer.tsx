'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'

interface MiniPlayerState {
  videoId: string
  title: string
  thumbnail?: string
  currentTime?: number
}

export function useMiniPlayer() {
  const [player, setPlayer] = useState<MiniPlayerState | null>(null)

  const open = (state: MiniPlayerState) => setPlayer(state)
  const close = () => setPlayer(null)

  return { player, open, close }
}

interface MiniPlayerOverlayProps {
  player: MiniPlayerState | null
  onClose: () => void
}

export default function MiniPlayerOverlay({ player, onClose }: MiniPlayerOverlayProps) {
  const [dismissed, setDismissed] = useState(false)

  useEffect(() => {
    if (player) setDismissed(false)
  }, [player])

  return (
    <AnimatePresence>
      {player && !dismissed && (
        <motion.div
          initial={{ y: 100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 100, opacity: 0 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="fixed bottom-16 left-0 right-0 z-50 px-2"
          style={{ paddingBottom: 'env(safe-area-inset-bottom)' }}
        >
          <Link
            href={`/watch/${player.videoId}`}
            className="flex items-center gap-3 p-2 rounded-2xl shadow-lg"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <div className="w-16 h-10 rounded-lg shrink-0 overflow-hidden" style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}>
              {player.thumbnail ? (
                <img src={player.thumbnail} alt="" className="w-full h-full object-cover" />
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth="1.5">
                    <polygon points="5 3 19 12 5 21 5 3" />
                  </svg>
                </div>
              )}
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-xs font-medium truncate" style={{ color: '#EAEAEA' }}>{player.title}</p>
            </div>
            <button
              onClick={(e) => { e.preventDefault(); setDismissed(true); onClose() }}
              className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 transition-all"
              style={{ color: '#8F8F8F' }}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </Link>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
