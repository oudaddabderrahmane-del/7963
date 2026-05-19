'use client'

import { useRef, useCallback } from 'react'

export function useVideoPreloader() {
  const preloaded = useRef(new Set<string>())

  const preload = useCallback((url?: string) => {
    if (!url || preloaded.current.has(url)) return
    preloaded.current.add(url)
    const link = document.createElement('link')
    link.rel = 'preload'
    link.as = 'video'
    link.href = url
    document.head.appendChild(link)
  }, [])

  const preloadOnHover = useCallback((url?: string) => {
    if (!url) return () => {}
    let timer: ReturnType<typeof setTimeout> | null = null
    return {
      onMouseEnter: () => {
        timer = setTimeout(() => preload(url), 200)
      },
      onMouseLeave: () => {
        if (timer) clearTimeout(timer)
      },
    }
  }, [preload])

  return { preload, preloadOnHover }
}
