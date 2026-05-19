'use client'

import { useCallback, useRef, useEffect } from 'react'
import { useRouter } from 'next/navigation'

export function useInstantTransition() {
  const router = useRouter()
  const prefetched = useRef(new Set<string>())
  const transitionCache = useRef(new Map<string, React.ReactNode>())

  const prefetch = useCallback(
    (href: string) => {
      if (!prefetched.current.has(href)) {
        router.prefetch(href)
        prefetched.current.add(href)
      }
    },
    [router]
  )

  const navigate = useCallback(
    (href: string) => {
      router.push(href)
    },
    [router]
  )

  const cacheComponent = useCallback(
    (key: string, component: React.ReactNode) => {
      transitionCache.current.set(key, component)
      setTimeout(() => transitionCache.current.delete(key), 5000)
    },
    []
  )

  useEffect(() => {
    return () => {
      prefetched.current.clear()
      transitionCache.current.clear()
    }
  }, [])

  return { prefetch, navigate, cacheComponent }
}

export function useViewTransition() {
  const supportViewTransition = typeof document !== 'undefined' && 'startViewTransition' in document

  const withTransition = useCallback(
    (callback: () => void) => {
      if (supportViewTransition) {
        ;(document as any).startViewTransition(callback)
      } else {
        callback()
      }
    },
    [supportViewTransition]
  )

  return { withTransition, supported: supportViewTransition }
}
