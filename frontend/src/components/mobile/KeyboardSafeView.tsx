'use client'

import { useState, useEffect, ReactNode } from 'react'

interface KeyboardSafeViewProps {
  children: ReactNode
  className?: string
  offset?: number
}

export default function KeyboardSafeView({ children, className, offset = 0 }: KeyboardSafeViewProps) {
  const [keyboardHeight, setKeyboardHeight] = useState(0)
  const [focused, setFocused] = useState(false)

  useEffect(() => {
    const onFocus = (e: FocusEvent) => {
      const target = e.target as HTMLElement
      if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA') {
        setFocused(true)
        setTimeout(() => {
          target.scrollIntoView({ behavior: 'smooth', block: 'center' })
        }, 100)
      }
    }
    const onBlur = () => setFocused(false)

    const handleResize = () => {
      if (focused && window.visualViewport) {
        const viewportHeight = window.visualViewport.height
        const windowHeight = window.innerHeight
        const diff = windowHeight - viewportHeight
        setKeyboardHeight(Math.max(0, diff))
      }
    }

    document.addEventListener('focusin', onFocus)
    document.addEventListener('focusout', onBlur)
    window.visualViewport?.addEventListener('resize', handleResize)

    return () => {
      document.removeEventListener('focusin', onFocus)
      document.removeEventListener('focusout', onBlur)
      window.visualViewport?.removeEventListener('resize', handleResize)
    }
  }, [focused])

  return (
    <div
      className={className}
      style={{
        paddingBottom: focused ? keyboardHeight + offset : 0,
        transition: 'padding-bottom 0.25s ease',
      }}
    >
      {children}
    </div>
  )
}
