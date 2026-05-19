'use client'

import { ReactNode, useCallback } from 'react'
import { motion } from 'framer-motion'

interface TapFeedbackProps {
  children: ReactNode
  onClick?: () => void
  className?: string
  scale?: number
  duration?: number
  disabled?: boolean
  as?: 'button' | 'div'
}

export default function TapFeedback({
  children,
  onClick,
  className = '',
  scale = 0.97,
  duration = 0.12,
  disabled,
  as = 'button',
}: TapFeedbackProps) {
  const handleClick = useCallback(() => {
    if (!disabled && onClick) onClick()
  }, [disabled, onClick])

  const Component = as

  return (
    <motion.div
      whileTap={{ scale }}
      transition={{ duration, ease: 'easeOut' }}
      className={className}
      style={{ display: 'inline-flex' }}
    >
      <Component
        onClick={handleClick}
        disabled={disabled}
        className="w-full h-full"
        style={{
          background: 'none',
          border: 'none',
          padding: 0,
          cursor: disabled ? 'default' : 'pointer',
          color: 'inherit',
          font: 'inherit',
        }}
      >
        {children}
      </Component>
    </motion.div>
  )
}

export function TapScale({ children, className, onClick, disabled }: { children: ReactNode; className?: string; onClick?: () => void; disabled?: boolean }) {
  return (
    <TapFeedback onClick={onClick} className={className} disabled={disabled} scale={0.97} duration={0.12}>
      {children}
    </TapFeedback>
  )
}
