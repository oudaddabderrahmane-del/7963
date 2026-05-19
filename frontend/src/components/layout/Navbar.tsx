'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import HeaderSearch from './HeaderSearch'
import NotificationBell from './NotificationBell'
import ProfileDropdown from './ProfileDropdown'
import FloatingCreateButton from '@/components/mobile/FloatingCreateButton'

const NAV_ITEMS = [
  { label: 'Feed', href: '/feed' },
  { label: 'Shorts', href: '/shorts' },
  { label: 'Live', href: '/streaming' },
  { label: 'Vehicles', href: '/vehicles' },
  { label: 'Riders', href: '/rider-finder' },
  { label: 'Companies', href: '/companies' },
  { label: 'Jobs', href: '/jobs' },
  { label: 'AI', href: '/ai' },
]

const MOBILE_BOTTOM_NAV = [
  { label: 'Home', href: '/', icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' },
  { label: 'Shorts', href: '/shorts', icon: 'M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z' },
  { label: 'Create', href: '/create', icon: 'M12 4v16m8-8H4' },
  { label: 'Analytics', href: '/analytics', icon: 'M13 17h8m-8 0V3m0 14l-4-4m4 4l4-4M3 17h4V9H3v8z' },
  { label: 'Profile', href: '/profiles', icon: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' },
]

export default function Navbar() {
  const { user } = useAuth()
  const pathname = usePathname()
  const [scrolled, setScrolled] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => { setMobileOpen(false) }, [pathname])

  return (
    <>
      <motion.header
        initial={{ y: -72, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.4, ease: 'easeOut' }}
        className="fixed top-0 left-0 right-0 z-50"
        style={{
          backgroundColor: scrolled ? 'rgba(9,9,9,0.88)' : 'rgba(9,9,9,0)',
          backdropFilter: scrolled ? 'blur(28px) saturate(1.2)' : 'none',
          WebkitBackdropFilter: scrolled ? 'blur(28px) saturate(1.2)' : 'none',
          borderBottom: scrolled ? '1px solid rgba(255,255,255,0.06)' : '1px solid rgba(255,255,255,0)',
          transition: 'background-color 0.6s cubic-bezier(0.22,1,0.36,1), backdrop-filter 0.6s cubic-bezier(0.22,1,0.36,1), border-color 0.6s cubic-bezier(0.22,1,0.36,1)',
        }}
      >
        <div className="mx-auto flex items-center justify-between" style={{ height: 68, paddingLeft: 28, paddingRight: 28, maxWidth: 1600 }}>
          <Link href="/" className="flex items-center shrink-0 gap-2.5 group">
            <div className="w-8 h-8 rounded-lg bg-white/5 flex items-center justify-center group-hover:bg-white/10 transition-colors">
              <svg width="16" height="16" viewBox="0 0 100 100" fill="#EAEAEA">
                <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" />
              </svg>
            </div>
            <span className="text-base font-bold tracking-tight text-[#EAEAEA]">7963</span>
          </Link>

          <nav className="hidden lg:flex items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const isActive = pathname.startsWith(item.href) && item.href !== '/'
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`px-3.5 py-2 rounded-lg text-[13px] font-medium transition-all ${
                    isActive
                      ? 'bg-white/10 text-[#EAEAEA]'
                      : 'text-[#8F8F8F] hover:text-[#EAEAEA] hover:bg-white/[0.04]'
                  }`}
                >
                  {item.label}
                </Link>
              )
            })}
          </nav>

          <div className="flex items-center gap-2.5">
            <div className="hidden md:block">
              <HeaderSearch />
            </div>

            {user ? (
              <>
                <Link
                  href="/notifications"
                  className={`p-2 rounded-xl transition-colors ${
                    pathname === '/notifications' ? 'bg-white/10' : 'hover:bg-white/[0.04]'
                  }`}
                >
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                    <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" />
                    <path d="M13.73 21a2 2 0 01-3.46 0" />
                  </svg>
                </Link>
                <NotificationBell />
                <ProfileDropdown user={user} />
              </>
            ) : (
              <div className="flex items-center gap-2">
                <Link href="/auth/login"
                  className="text-xs font-medium px-4 py-2 rounded-full transition-all"
                  style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
                  onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.2)'; e.currentTarget.style.color = '#EAEAEA' }}
                  onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.color = '#8F8F8F' }}
                >
                  Sign In
                </Link>
                <Link href="/auth/register"
                  className="text-xs font-medium px-4 py-2 rounded-full transition-all bg-[#EAEAEA] text-[#090909] hover:bg-white"
                >
                  Join
                </Link>
              </div>
            )}

            <button onClick={() => setMobileOpen(!mobileOpen)}
              className="lg:hidden w-9 h-9 flex items-center justify-center rounded-xl bg-white/[0.04] border border-white/[0.08] hover:bg-white/[0.08] transition-colors"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="2">
                {mobileOpen ? <path d="M18 6L6 18M6 6l12 12" /> : <><line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" /></>}
              </svg>
            </button>
          </div>
        </div>

        <AnimatePresence>
          {mobileOpen && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.25 }}
              className="lg:hidden overflow-hidden border-t border-white/[0.06] bg-[#090909]/98 backdrop-blur-2xl"
            >
              <div className="px-5 py-4 space-y-0.5">
                {NAV_ITEMS.map(item => (
                  <Link key={item.href} href={item.href}
                    className={`block px-4 py-3 text-sm rounded-lg transition-colors ${
                      pathname.startsWith(item.href) && item.href !== '/'
                        ? 'bg-white/10 text-[#EAEAEA]'
                        : 'text-[#8F8F8F] hover:bg-white/[0.04] hover:text-[#EAEAEA]'
                    }`}
                  >
                    {item.label}
                  </Link>
                ))}
                <div className="pt-3 px-1">
                  <input type="text" placeholder="Search riders, cars, tracks..."
                    className="w-full outline-none text-sm px-4 py-2.5 rounded-xl bg-white/[0.06] border border-white/[0.08] text-[#EAEAEA] placeholder:text-[#6F6F6F]"
                  />
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.header>

      <div style={{ height: 68 }} />

      <div className="lg:hidden fixed bottom-0 left-0 right-0 z-50 bg-[#090909]/95 border-t border-white/[0.06] backdrop-blur-2xl">
        <div className="flex items-center justify-around h-14">
          {MOBILE_BOTTOM_NAV.map(item => {
            const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href))
            return (
              <Link key={item.label} href={item.href} className="flex flex-col items-center justify-center gap-0.5 relative">
                <svg width="20" height="20" viewBox="0 0 24 24" fill={isActive ? '#EAEAEA' : 'none'} stroke={isActive ? '#EAEAEA' : '#8F8F8F'} strokeWidth={isActive ? 2 : 1.5}>
                  <path d={item.icon} />
                </svg>
                <span className={`text-[9px] font-medium ${isActive ? 'text-[#EAEAEA]' : 'text-[#6F6F6F]'}`}>{item.label}</span>
              </Link>
            )
          })}
        </div>
      </div>

      <div className="lg:hidden h-14" />

      <FloatingCreateButton collapsed />
    </>
  )
}
