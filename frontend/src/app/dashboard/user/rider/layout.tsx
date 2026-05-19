'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'

const SIDEBAR_ITEMS = [
  { label: 'Dashboard', href: '/dashboard/user/rider', icon: '▦' },
  { label: 'Posts', href: '/dashboard/user/rider/posts', icon: '⊞' },
  { label: 'Shorts', href: '/dashboard/user/rider/shorts', icon: '▤' },
  { label: 'Videos', href: '/dashboard/user/rider/videos', icon: '▶' },
  { label: 'Live', href: '/dashboard/user/rider/live', icon: '●' },
  { label: 'Garage', href: '/dashboard/user/rider/garage', icon: '⬡' },
  { label: 'Telemetry', href: '/dashboard/user/rider/telemetry', icon: '≋' },
  { label: 'Rankings', href: '/dashboard/user/rider/rankings', icon: '⌗' },
  { label: 'Sponsorship', href: '/dashboard/user/rider/sponsorship', icon: '⟡' },
  { label: 'Earnings', href: '/dashboard/user/rider/earnings', icon: '$' },
  { label: 'Wallet', href: '/dashboard/user/rider/wallet', icon: '⊞' },
  { label: 'Profile', href: '/dashboard/user/rider/profile', icon: '◈' },
]

export default function RiderDashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-black flex">
      <div className="grain-overlay" />
      <aside className={`fixed lg:sticky top-16 lg:top-16 left-0 z-40 h-[calc(100vh-4rem)] w-64 bg-black/90 border-r border-white/10 backdrop-blur-xl transition-transform duration-300 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
        <div className="p-4 space-y-1 overflow-y-auto h-full">
          {SIDEBAR_ITEMS.map((item) => {
            const active = pathname === item.href
            return (
              <Link key={item.href} href={item.href}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm transition-all ${
                  active
                    ? 'bg-white text-black font-semibold'
                    : 'text-white/50 hover:text-white hover:bg-white/5'
                }`}>
                <span className="text-lg w-6 text-center">{item.icon}</span>
                {item.label}
              </Link>
            )
          })}
        </div>
      </aside>
      <div className="flex-1 min-w-0 p-6 pt-24 lg:pt-6">
        <button onClick={() => setSidebarOpen(!sidebarOpen)} className="lg:hidden fixed bottom-6 right-6 z-50 w-12 h-12 rounded-full bg-white text-black flex items-center justify-center shadow-lg">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 12h18M3 6h18M3 18h18"/></svg>
        </button>
        {children}
      </div>
    </div>
  )
}
