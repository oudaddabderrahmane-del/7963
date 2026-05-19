'use client'

import { useState } from 'react'
import { usePathname } from 'next/navigation'
import Link from 'next/link'

const SIDEBAR_LINKS = [
  { href: '/dashboard/admin', label: 'Dashboard', icon: '📊' },
  { href: '/dashboard/admin/moderation', label: 'Moderation', icon: '🛡️' },
  { href: '/dashboard/admin/incidents', label: 'Incidents', icon: '⚠️' },
  { href: '/dashboard/admin/users', label: 'Users', icon: '👥' },
  { href: '/dashboard/admin/status', label: 'System Status', icon: '📡' },
  { href: '/dashboard/admin/security', label: 'Security', icon: '🔐' },
  { href: '/dashboard/admin/settings', label: 'Settings', icon: '⚙️' },
]

export default function AdminDashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-[#090909]">
      <div className="flex">
        <aside className={`fixed lg:sticky top-0 left-0 z-40 h-screen w-64 bg-[#111111] border-r border-white/[0.08] flex flex-col transition-transform lg:translate-x-0 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}`}>
          <div className="p-5 border-b border-white/[0.08]">
            <div className="flex items-center gap-2">
              <span className="text-lg">🏁</span>
              <div>
                <p className="text-sm font-semibold text-[#EAEAEA]">Admin Panel</p>
                <p className="text-[10px] text-[#8F8F8F]">Dashboard v1.0</p>
              </div>
            </div>
          </div>
          <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
            {SIDEBAR_LINKS.map(link => {
              const isActive = pathname === link.href
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setSidebarOpen(false)}
                  className={`flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm transition-all ${
                    isActive ? 'bg-white/[0.08] text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA] hover:bg-white/[0.04]'
                  }`}
                >
                  <span>{link.icon}</span>
                  {link.label}
                </Link>
              )
            })}
          </nav>
          <div className="p-4 border-t border-white/[0.08]">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-green-400/20 flex items-center justify-center">
                <div className="w-2 h-2 rounded-full bg-green-400" />
              </div>
              <span className="text-xs text-green-400 font-medium">System Online</span>
            </div>
          </div>
        </aside>

        {sidebarOpen && (
          <div className="fixed inset-0 z-30 bg-black/60 lg:hidden" onClick={() => setSidebarOpen(false)} />
        )}

        <div className="flex-1 min-w-0">
          <header className="sticky top-0 z-20 bg-[#090909]/80 backdrop-blur-lg border-b border-white/[0.08] px-4 sm:px-8">
            <div className="flex items-center justify-between h-16">
              <button onClick={() => setSidebarOpen(true)} className="lg:hidden w-9 h-9 rounded-lg flex items-center justify-center text-[#8F8F8F] hover:text-[#EAEAEA] hover:bg-white/[0.06]">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" />
                </svg>
              </button>
              <div className="flex items-center gap-3 ml-auto">
                <div className="relative hidden sm:block">
                  <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-[#8F8F8F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
                  </svg>
                  <input type="text" placeholder="Search..." className="w-48 lg:w-64 pl-9 pr-3 py-2 text-xs bg-white/[0.04] border border-white/[0.08] rounded-lg text-[#EAEAEA] placeholder-[#8F8F8F] focus:outline-none focus:border-white/20" />
                </div>
                <div className="w-8 h-8 rounded-full bg-white/[0.06] flex items-center justify-center text-xs font-bold text-[#EAEAEA]">A</div>
              </div>
            </div>
          </header>
          <main className="p-4 sm:p-8">
            {children}
          </main>
        </div>
      </div>
    </div>
  )
}
