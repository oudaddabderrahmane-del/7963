'use client'

import { useEffect, useState } from 'react'
import { HeroSection, FeedSection, ShortsRail, LiveCarousel, RiderSpotlight, CompanyShowcase, EngineeringHub, EventsStrip, SearchOverlay, NotificationPanel, MobileNav, StatsBar, EcosystemFeatures } from './_home'
import { getVideoFeed, getTrendingVideos, getActiveStreams, listProfiles } from '@/lib/api/social'
import { getHomeFeed, getUpcomingEvents, getFeaturedCompanies, getTopRiders, getEngineeringContent } from '@/lib/api/social'
import './globals.css'

export default function HomePage() {
  const [showIntro, setShowIntro] = useState(true)
  const [particles, setParticles] = useState<{ x: number; y: number; size: number; speed: number; delay: number }[]>([])
  const [mousePos, setMousePos] = useState({ x: 0.5, y: 0.5 })
  const [searchOpen, setSearchOpen] = useState(false)
  const [notifsOpen, setNotifsOpen] = useState(false)

  const [feedTab, setFeedTab] = useState('For You')
  const [feedItems, setFeedItems] = useState<any[]>([])
  const [feedLoading, setFeedLoading] = useState(true)

  const [shorts, setShorts] = useState<any[]>([])
  const [shortsLoading, setShortsLoading] = useState(true)

  const [streams, setStreams] = useState<any[]>([])
  const [streamsLoading, setStreamsLoading] = useState(true)

  const [riders, setRiders] = useState<any[]>([])
  const [ridersLoading, setRidersLoading] = useState(true)

  const [companies, setCompanies] = useState<any[]>([])
  const [companiesLoading, setCompaniesLoading] = useState(true)

  const [engItems, setEngItems] = useState<any[]>([])
  const [engLoading, setEngLoading] = useState(true)

  const [events, setEvents] = useState<any[]>([])
  const [eventsLoading, setEventsLoading] = useState(true)

  useEffect(() => {
    const p = Array.from({ length: 40 }, () => ({
      x: Math.random(),
      y: Math.random(),
      size: Math.random() * 2 + 0.5,
      speed: Math.random() * 0.5 + 0.2,
      delay: Math.random() * 5,
    }))
    setParticles(p)
    const timer = setTimeout(() => setShowIntro(false), 3500)
    const skipIntro = () => { clearTimeout(timer); setShowIntro(false) }
    const handleMouse = (e: MouseEvent) => setMousePos({ x: e.clientX / window.innerWidth, y: e.clientY / window.innerHeight })
    window.addEventListener('click', skipIntro, { once: true })
    window.addEventListener('keydown', skipIntro, { once: true })
    window.addEventListener('mousemove', handleMouse)
    return () => { clearTimeout(timer); window.removeEventListener('click', skipIntro); window.removeEventListener('keydown', skipIntro); window.removeEventListener('mousemove', handleMouse) }
  }, [])

  useEffect(() => {
    const load = async () => {
      try {
        const [feedRes, shortRes, streamRes, riderRes, coRes, engRes, evRes] = await Promise.all([
          getHomeFeed({ tab: feedTab.toLowerCase().replace(/\s+/g, '_'), page_size: 12 }).catch(() => getVideoFeed({ page_size: 12 }).catch(() => ({ data: [] }))),
          getTrendingVideos({ page_size: 8 }).catch(() => ({ data: [] })),
          getActiveStreams({ page_size: 10 }).catch(() => ({ data: [] })),
          getTopRiders({ limit: 8 }).catch(() => listProfiles({ role: 'rider', page_size: 8 }).catch(() => ({ data: [] }))),
          getFeaturedCompanies({ page_size: 6 }).catch(() => listProfiles({ role: 'company', page_size: 6 }).catch(() => ({ data: [] }))),
          getEngineeringContent({ page_size: 3 }).catch(() => ({ data: [] })),
          getUpcomingEvents({ page_size: 6 }).catch(() => ({ data: [] })),
        ])
        setFeedItems(feedRes.data || [])
        setShorts(shortRes.data || [])
        setStreams(streamRes.data || [])
        setRiders(riderRes.data || [])
        setCompanies(coRes.data || [])
        setEngItems(engRes.data || [])
        setEvents(evRes.data || [])
      } catch { /* noop */ }
      finally {
        setFeedLoading(false)
        setShortsLoading(false)
        setStreamsLoading(false)
        setRidersLoading(false)
        setCompaniesLoading(false)
        setEngLoading(false)
        setEventsLoading(false)
      }
    }
    load()
  }, [feedTab])

  const handleKey = (e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') { e.preventDefault(); setSearchOpen(true) }
  }

  useEffect(() => {
    window.addEventListener('keydown', handleKey)
    return () => window.removeEventListener('keydown', handleKey)
  }, [])

  if (showIntro) {
    return (
      <div className="fixed inset-0 z-[100] flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
        <div className="text-center relative">
          <div className="w-32 h-32 mx-auto mb-8 relative">
            <div className="absolute inset-0 rounded-full blur-2xl animate-pulse" style={{ backgroundColor: 'rgba(255,255,255,0.06)' }} />
            <svg viewBox="0 0 100 100" className="w-full h-full relative" style={{ animation: 'spin 15s linear infinite' }}>
              <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#EAEAEA" />
            </svg>
          </div>
          <h1 className="text-7xl md:text-9xl font-black tracking-tighter mb-4" style={{ color: '#EAEAEA' }}>7963</h1>
          <p className="text-sm uppercase tracking-[0.3em] animate-pulse" style={{ color: 'rgba(255,255,255,0.15)' }}>Initializing System...</p>
          <div className="mt-8 max-w-xs mx-auto">
            <div className="h-0.5 rounded-full overflow-hidden" style={{ backgroundColor: 'rgba(255,255,255,0.06)' }}>
              <div className="h-full rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA', width: '100%', animationDuration: '3s' }} />
            </div>
          </div>
          <p className="mt-6 text-xs" style={{ color: 'rgba(255,255,255,0.08)' }}>Click anywhere to skip</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <HeroSection particles={particles} mousePos={mousePos} />

      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 space-y-24 sm:space-y-32 pb-24 sm:pb-32">
        <StatsBar />

        <FeedSection
          items={feedItems}
          loading={feedLoading}
          activeTab={feedTab}
          onTabChange={setFeedTab}
        />

        <ShortsRail shorts={shorts} loading={shortsLoading} />

        <LiveCarousel streams={streams} loading={streamsLoading} />

        <RiderSpotlight riders={riders} loading={ridersLoading} />

        <CompanyShowcase companies={companies} loading={companiesLoading} />

        <EngineeringHub items={engItems} loading={engLoading} />

        <EventsStrip events={events} loading={eventsLoading} />

        <EcosystemFeatures />
      </div>

      <SearchOverlay open={searchOpen} onClose={() => setSearchOpen(false)} />
      <NotificationPanel open={notifsOpen} onClose={() => setNotifsOpen(false)} />
      <MobileNav />
    </div>
  )
}
