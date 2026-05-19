'use client'

import { useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'

type DeepLinkHandler = (params: Record<string, string>) => void

interface DeepLinkRoute {
  pattern: RegExp
  path: string
  handler?: DeepLinkHandler
}

const ROUTES: DeepLinkRoute[] = [
  { pattern: /^video\/(.+)$/, path: '/watch/[id]' },
  { pattern: /^short\/(.+)$/, path: '/shorts' },
  { pattern: /^profile\/(.+)$/, path: '/profile/[id]' },
  { pattern: /^live\/(.+)$/, path: '/live/[id]' },
  { pattern: /^vehicle\/(.+)$/, path: '/vehicles/[id]' },
  { pattern: /^job\/(.+)$/, path: '/jobs/[id]' },
  { pattern: /^post\/(.+)$/, path: '/post/[id]' },
  { pattern: /^search\/(.+)$/, path: '/search' },
  { pattern: /^settings/, path: '/settings' },
  { pattern: /^pricing/, path: '/pricing' },
]

export function useDeepLink() {
  const router = useRouter()

  const resolve = useCallback((path: string): string | null => {
    for (const route of ROUTES) {
      const match = path.match(route.pattern)
      if (match) {
        const param = match[1]
        return route.path.replace('[id]', param)
      }
    }
    return null
  }, [])

  const navigate = useCallback((href: string) => {
    const resolved = resolve(href)
    if (resolved) {
      router.push(resolved)
      return true
    }
    if (href.startsWith('http')) {
      window.open(href, '_blank', 'noopener')
      return true
    }
    router.push(href)
    return true
  }, [router, resolve])

  useEffect(() => {
    const handler = (event: MessageEvent) => {
      if (event.data?.type === 'deep-link' && event.data?.path) {
        navigate(event.data.path)
      }
    }
    window.addEventListener('message', handler)
    return () => window.removeEventListener('message', handler)
  }, [navigate])

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const link = params.get('link')
    if (link) {
      navigate(link)
    }
  }, [navigate])

  useEffect(() => {
    const handler = (e: Event) => {
      const custom = e as CustomEvent
      if (custom.detail?.path) {
        navigate(custom.detail.path)
      }
    }
    window.addEventListener('navigate-deep', handler as any)
    return () => window.removeEventListener('navigate-deep', handler as any)
  }, [navigate])

  return { navigate, resolve }
}

export function triggerDeepLink(path: string) {
  const event = new CustomEvent('navigate-deep', { detail: { path } })
  window.dispatchEvent(event)
}
