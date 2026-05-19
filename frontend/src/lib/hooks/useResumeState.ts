'use client'

import { useState, useCallback } from 'react'

const RESUME_PREFIX = 'resume_'

export function useResumeState<T>(key: string, defaultValue: T) {
  const fullKey = `${RESUME_PREFIX}${key}`

  const [state, setState] = useState<T>(() => {
    if (typeof window === 'undefined') return defaultValue
    try {
      const stored = sessionStorage.getItem(fullKey)
      return stored ? JSON.parse(stored) : defaultValue
    } catch { return defaultValue }
  })

  const updateState = useCallback((value: T | ((prev: T) => T)) => {
    setState((prev) => {
      const next = typeof value === 'function' ? (value as (prev: T) => T)(prev) : value
      if (typeof window !== 'undefined') {
        sessionStorage.setItem(fullKey, JSON.stringify(next))
      }
      return next
    })
  }, [fullKey])

  const clearState = useCallback(() => {
    if (typeof window !== 'undefined') {
      sessionStorage.removeItem(fullKey)
    }
    setState(defaultValue)
  }, [fullKey, defaultValue])

  return [state, updateState, clearState] as const
}

export function useScrollResume(key: string) {
  const fullKey = `${RESUME_PREFIX}scroll_${key}`

  const saveScroll = useCallback(() => {
    if (typeof window === 'undefined') return
    sessionStorage.setItem(fullKey, String(window.scrollY))
  }, [fullKey])

  const restoreScroll = useCallback(() => {
    if (typeof window === 'undefined') return
    try {
      const stored = sessionStorage.getItem(fullKey)
      if (stored) {
        const y = parseInt(stored, 10)
        if (!isNaN(y)) {
          requestAnimationFrame(() => window.scrollTo(0, y))
        }
      }
    } catch {}
  }, [fullKey])

  const clearScroll = useCallback(() => {
    if (typeof window !== 'undefined') {
      sessionStorage.removeItem(fullKey)
    }
  }, [fullKey])

  return { saveScroll, restoreScroll, clearScroll }
}

export function resumeSessionStorage() {
  if (typeof window === 'undefined') return {}

  const keys = Object.keys(sessionStorage).filter((k) => k.startsWith(RESUME_PREFIX))
  const data: Record<string, any> = {}
  keys.forEach((k) => {
    try {
      data[k.replace(RESUME_PREFIX, '')] = JSON.parse(sessionStorage.getItem(k) || 'null')
    } catch {}
  })
  return data
}

export function clearAllResumeState() {
  if (typeof window === 'undefined') return
  const keys = Object.keys(sessionStorage).filter((k) => k.startsWith(RESUME_PREFIX))
  keys.forEach((k) => sessionStorage.removeItem(k))
}
