'use client'

import { useState, useCallback, useRef } from 'react'

interface OptimisticState<T> {
  data: T
  pending: boolean
  error: string | null
}

export function useOptimistic<T>(
  initialData: T,
  revertDelay = 3000
) {
  const [state, setState] = useState<OptimisticState<T>>({ data: initialData, pending: false, error: null })
  const revertTimers = useRef<Map<string, ReturnType<typeof setTimeout>>>(new Map())

  const optimisticUpdate = useCallback(
    (update: Partial<T> | ((prev: T) => T), rollback?: Partial<T> | ((prev: T) => T)) => {
      clearPendingReverts()

      setState(prev => {
        const newData = typeof update === 'function' ? (update as (prev: T) => T)(prev.data) : { ...prev.data, ...update }
        return { ...prev, data: newData as T, pending: true, error: null }
      })

      return {
        success: () => {
          setState(prev => ({ ...prev, pending: false }))
        },
        fail: (error: string) => {
          setState(prev => {
            const rolledBack = typeof rollback === 'function'
              ? (rollback as (prev: T) => T)(prev.data)
              : rollback
                ? { ...prev.data, ...rollback }
                : prev.data
            return { ...prev, data: rolledBack as T, pending: false, error }
          })
        },
      }
    },
    []
  )

  const clearPendingReverts = () => {
    revertTimers.current.forEach(timer => clearTimeout(timer))
    revertTimers.current.clear()
  }

  const setData = useCallback((data: T | ((prev: T) => T)) => {
    setState(prev => ({
      ...prev,
      data: typeof data === 'function' ? (data as (prev: T) => T)(prev.data) : data,
      error: null,
    }))
  }, [])

  const clearError = useCallback(() => {
    setState(prev => ({ ...prev, error: null }))
  }, [])

  return { ...state, optimisticUpdate, setData, clearError }
}

export function useOptimisticLike(initialLiked: boolean, initialCount: number) {
  const [liked, setLiked] = useState(initialLiked)
  const [count, setCount] = useState(initialCount)
  const [pending, setPending] = useState(false)

  const toggle = useCallback(() => {
    setPending(true)
    const wasLiked = liked
    setLiked(!wasLiked)
    setCount(c => wasLiked ? c - 1 : c + 1)

    return {
      rollback: () => {
        setLiked(wasLiked)
        setCount(c => wasLiked ? c + 1 : c - 1)
        setPending(false)
      },
      confirm: () => setPending(false),
    }
  }, [liked])

  return { liked, count, pending, toggle }
}

export function useOptimisticFollow(initialFollowing: boolean) {
  const [following, setFollowing] = useState(initialFollowing)
  const [pending, setPending] = useState(false)

  const toggle = useCallback(() => {
    setPending(true)
    const wasFollowing = following
    setFollowing(!wasFollowing)

    return {
      rollback: () => { setFollowing(wasFollowing); setPending(false) },
      confirm: () => setPending(false),
    }
  }, [following])

  return { following, pending, toggle }
}
