'use client'

import { type ReactNode } from 'react'
import { motion, useSpring, useTransform } from 'framer-motion'
import { usePullToRefresh } from '@/lib/hooks/usePullToRefresh'

interface Props {
  onRefresh: () => Promise<void>
  children: ReactNode
  className?: string
}

export default function PullToRefresh({ onRefresh, children, className }: Props) {
  const { pullDistance, pullProgress, refreshing, containerRef, PullIndicator } = usePullToRefresh({
    onRefresh,
    threshold: 80,
  })

  return (
    <div ref={containerRef} className={`overflow-auto overscroll-none ${className || ''}`} style={{ WebkitOverflowScrolling: 'touch' }}>
      <PullIndicator />
      <motion.div
        style={{
          y: refreshing ? 50 : pullDistance * 0.3,
          transition: refreshing ? 'y 0.3s ease' : undefined,
        }}
      >
        {children}
      </motion.div>
    </div>
  )
}
