'use client'

import { useRef, useCallback, useState } from 'react'

interface SwipeHandlers {
  onSwipeLeft?: () => void
  onSwipeRight?: () => void
  onSwipeUp?: () => void
  onSwipeDown?: () => void
}

interface SwipeState {
  swiping: boolean
  direction: 'left' | 'right' | 'up' | 'down' | null
  distance: number
}

const SWIPE_THRESHOLD = 50

export function useSwipe(handlers: SwipeHandlers = {}) {
  const startRef = useRef({ x: 0, y: 0 })
  const [state, setState] = useState<SwipeState>({
    swiping: false,
    direction: null,
    distance: 0,
  })

  const onTouchStart = useCallback((e: React.TouchEvent | React.MouseEvent) => {
    const pos = 'touches' in e
      ? { x: e.touches[0].clientX, y: e.touches[0].clientY }
      : { x: e.clientX, y: e.clientY }
    startRef.current = pos
    setState({ swiping: true, direction: null, distance: 0 })
  }, [])

  const onTouchMove = useCallback((e: React.TouchEvent | React.MouseEvent) => {
    if (!state.swiping) return
    const pos = 'touches' in e
      ? { x: e.touches[0].clientX, y: e.touches[0].clientY }
      : { x: e.clientX, y: e.clientY }
    const dx = pos.x - startRef.current.x
    const dy = pos.y - startRef.current.y
    const absDx = Math.abs(dx)
    const absDy = Math.abs(dy)

    let direction: SwipeState['direction'] = null
    let distance = 0

    if (absDx > absDy && absDx > 10) {
      direction = dx > 0 ? 'right' : 'left'
      distance = absDx
    } else if (absDy > absDx && absDy > 10) {
      direction = dy > 0 ? 'down' : 'up'
      distance = absDy
    }

    setState({ swiping: true, direction, distance })
  }, [state.swiping])

  const onTouchEnd = useCallback(() => {
    if (state.direction && state.distance > SWIPE_THRESHOLD) {
      switch (state.direction) {
        case 'left': handlers.onSwipeLeft?.(); break
        case 'right': handlers.onSwipeRight?.(); break
        case 'up': handlers.onSwipeUp?.(); break
        case 'down': handlers.onSwipeDown?.(); break
      }
    }
    setState({ swiping: false, direction: null, distance: 0 })
  }, [state.direction, state.distance, handlers])

  return {
    swipeHandlers: {
      onTouchStart,
      onTouchMove,
      onTouchEnd,
    },
    swipeState: state,
  }
}
