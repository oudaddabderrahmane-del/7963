'use client'

import { ReactNode, useRef, useEffect } from 'react'

interface MomentumScrollViewProps {
  children: ReactNode
  className?: string
  style?: React.CSSProperties
}

export default function MomentumScrollView({ children, className, style }: MomentumScrollViewProps) {
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    (el.style as any).webkitOverflowScrolling = 'touch'
  }, [])

  return (
    <div
      ref={ref}
      className={className}
      style={{
        overflowY: 'auto',
        overscrollBehavior: 'contain',
        WebkitOverflowScrolling: 'touch',
        scrollBehavior: 'smooth',
        ...style,
      }}
    >
      {children}
    </div>
  )
}
