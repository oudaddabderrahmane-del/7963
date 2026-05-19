'use client'

import { useEffect, useRef } from 'react'
import { useRouter } from 'next/navigation'

interface RoutePrefetcherProps {
  routes: { href: string; preload?: boolean }[]
}

export default function RoutePrefetcher({ routes }: RoutePrefetcherProps) {
  const router = useRouter()
  const prefetched = useRef(new Set<string>())

  useEffect(() => {
    routes.forEach(route => {
      if (!prefetched.current.has(route.href)) {
        prefetched.current.add(route.href)
        router.prefetch(route.href)
      }
    })
  }, [routes, router])

  return null
}

export function useHoverPrefetch() {
  const router = useRouter()

  const prefetchOnHover = (href: string) => {
    router.prefetch(href)
  }

  return { prefetchOnHover }
}

export function createHoverPrefetchHandler(href: string) {
  let timer: ReturnType<typeof setTimeout> | null = null
  let prefetched = false

  const onMouseEnter = () => {
    timer = setTimeout(() => {
      if (!prefetched) {
        prefetched = true
        const link = document.createElement('link')
        link.rel = 'prefetch'
        link.href = href
        document.head.appendChild(link)
      }
    }, 100)
  }

  const onMouseLeave = () => {
    if (timer) clearTimeout(timer)
  }

  return { onMouseEnter, onMouseLeave }
}
