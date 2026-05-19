'use client'

import { createContext, useContext, useState, ReactNode, useCallback } from 'react'
import MiniPlayerOverlay, { useMiniPlayer } from '@/components/mobile/MiniPlayer'

interface MiniPlayerContextType {
  open: (state: { videoId: string; title: string; thumbnail?: string }) => void
  close: () => void
  current: { videoId: string; title: string; thumbnail?: string } | null
}

const MiniPlayerContext = createContext<MiniPlayerContextType>({
  open: () => {},
  close: () => {},
  current: null,
})

export function useMiniPlayerContext() {
  return useContext(MiniPlayerContext)
}

export function MiniPlayerProvider({ children }: { children: ReactNode }) {
  const mp = useMiniPlayer()

  return (
    <MiniPlayerContext.Provider value={{ open: mp.open, close: mp.close, current: mp.player }}>
      {children}
      <MiniPlayerOverlay player={mp.player} onClose={mp.close} />
    </MiniPlayerContext.Provider>
  )
}
