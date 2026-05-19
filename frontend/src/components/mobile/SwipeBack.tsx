'use client'

import { useRef, ReactNode, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'

interface SwipeBackProps {
  children: ReactNode
  className?: string
  enabled?: boolean
}

export default function SwipeBack({ children, className, enabled = true }: SwipeBackProps) {
  const router = useRouter()
  const startX = useRef(0)
  const offsetX = useRef(0)
  const containerRef = useRef<HTMLDivElement>(null)
  const swiping = useRef(false)

  const handleTouchStart = useCallback((e: React.TouchEvent) => {
    if (!enabled) return
    if (e.touches[0].clientX < 40) {
      startX.current = e.touches[0].clientX
      swiping.current = true
    }
  }, [enabled])

  const handleTouchMove = useCallback((e: React.TouchEvent) => {
    if (!swiping.current || !containerRef.current) return
    const dx = e.touches[0].clientX - startX.current
    if (dx > 0) {
      offsetX.current = dx
      containerRef.current.style.transform = `translateX(${dx * 0.4}px)`
      containerRef.current.style.opacity = `${1 - dx / 400}`
    }
  }, [])

  const handleTouchEnd = useCallback(() => {
    if (!swiping.current || !containerRef.current) return
    swiping.current = false
    if (offsetX.current > 120) {
      containerRef.current.style.transition = 'transform 0.2s, opacity 0.2s'
      containerRef.current.style.transform = 'translateX(100%)'
      containerRef.current.style.opacity = '0'
      setTimeout(() => router.back(), 200)
    } else {
      containerRef.current.style.transition = 'transform 0.2s, opacity 0.2s'
      containerRef.current.style.transform = ''
      containerRef.current.style.opacity = '1'
      setTimeout(() => {
        if (containerRef.current) {
          containerRef.current.style.transition = ''
        }
      }, 200)
    }
    offsetX.current = 0
  }, [router])

  return (
    <motion.div
      ref={containerRef}
      className={className}
      onTouchStart={handleTouchStart}
      onTouchMove={handleTouchMove}
      onTouchEnd={handleTouchEnd}
    >
      {children}
    </motion.div>
  )
}
