'use client'

import { useEffect, useCallback, useRef } from 'react'
import { useRouter } from 'next/navigation'

const CRITICAL_ROUTES = [
  '/feed', '/shorts', '/live', '/search',
  '/pricing', '/notifications', '/ai',
  '/jobs', '/vehicles', '/tracks/rankings',
]

export function useCriticalRoutePrefetch() {
  const router = useRouter()
  const prefetched = useRef(new Set<string>())

  useEffect(() => {
    CRITICAL_ROUTES.forEach((route) => {
      if (!prefetched.current.has(route)) {
        router.prefetch(route)
        prefetched.current.add(route)
      }
    })
  }, [router])
}

export function useHoverPrefetch() {
  const router = useRouter()
  const timerRef = useRef<ReturnType<typeof setTimeout>>()

  const prefetch = useCallback(
    (href: string) => {
      if (timerRef.current) clearTimeout(timerRef.current)
      timerRef.current = setTimeout(() => {
        router.prefetch(href)
      }, 100)
    },
    [router]
  )

  useEffect(() => () => { if (timerRef.current) clearTimeout(timerRef.current) }, [])

  return prefetch
}

export function useInViewPrefetch(threshold = 0.1) {
  const router = useRouter()
  const observerRef = useRef<IntersectionObserver | null>(null)

  const observe = useCallback(
    (element: HTMLElement | null, href: string) => {
      if (!element || typeof IntersectionObserver === 'undefined') return

      if (observerRef.current) observerRef.current.disconnect()

      observerRef.current = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              router.prefetch(href)
              observerRef.current?.disconnect()
            }
          })
        },
        { threshold }
      )

      observerRef.current.observe(element)
    },
    [router, threshold]
  )

  useEffect(
    () => () => observerRef.current?.disconnect(),
    []
  )

  return observe
}
