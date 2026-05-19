'use client'

import { Suspense, lazy, ReactNode, useEffect, useState } from 'react'
import { usePathname } from 'next/navigation'
import { AnimatePresence } from 'framer-motion'
import PageTransition from '@/components/common/PageTransition'
import SwipeBack from '@/components/mobile/SwipeBack'
import { MiniPlayerProvider } from './MiniPlayerContext'

const Navbar = lazy(() => import('./Navbar'))
const Footer = lazy(() => import('./Footer'))
const LeftSidebar = lazy(() => import('./LeftSidebar'))
const RightSmartPanel = lazy(() => import('./RightSmartPanel'))

const SAFE_AREA_TOP = 'env(safe-area-inset-top, 0px)'
const SAFE_AREA_BOTTOM = 'env(safe-area-inset-bottom, 0px)'

interface AppLayoutProps {
  children: ReactNode
}

export default function AppLayout({ children }: AppLayoutProps) {
  const pathname = usePathname()
  const [mounted, setMounted] = useState(false)

  useEffect(() => { setMounted(true) }, [])

  const noLayout = pathname?.startsWith('/auth/') || pathname?.startsWith('/streaming/live')
  const isMobile = typeof window !== 'undefined' && window.innerWidth < 768

  if (!mounted) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
        <div className="w-5 h-5 rounded-full animate-spin" style={{ border: '1px solid rgba(255,255,255,0.1)', borderTopColor: '#EAEAEA' }} />
      </div>
    )
  }

  if (noLayout) {
    return (
      <MiniPlayerProvider>
        <div className="min-h-screen" style={{ backgroundColor: '#090909', paddingTop: SAFE_AREA_TOP, paddingBottom: SAFE_AREA_BOTTOM }}>
          {children}
        </div>
      </MiniPlayerProvider>
    )
  }

  return (
    <MiniPlayerProvider>
      <SwipeBack enabled={isMobile}>
        <div
          className="min-h-screen flex flex-col"
          style={{
            backgroundColor: '#090909',
            paddingTop: SAFE_AREA_TOP,
            paddingBottom: SAFE_AREA_BOTTOM,
          }}
        >
          <Suspense fallback={null}>
            <Navbar />
          </Suspense>

          <div className="flex flex-1" style={{ marginTop: 72 }}>
            <Suspense fallback={null}>
              <LeftSidebar />
            </Suspense>

            <main className="flex-1 min-w-0">
              <AnimatePresence mode="wait">
                <PageTransition key={pathname}>
                  {children}
                </PageTransition>
              </AnimatePresence>
              <Suspense fallback={null}>
                <Footer />
              </Suspense>
            </main>

            <Suspense fallback={null}>
              <RightSmartPanel />
            </Suspense>
          </div>
        </div>
      </SwipeBack>
    </MiniPlayerProvider>
  )
}
