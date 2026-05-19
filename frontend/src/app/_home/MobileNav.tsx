'use client'

import Link from 'next/link'

const ITEMS = [
  {
    label: 'Home', href: '/',
    icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6',
  },
  {
    label: 'Shorts', href: '/shorts',
    icon: 'M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z',
  },
  {
    label: 'Create', href: '/create',
    icon: 'M12 4v16m8-8H4',
  },
  {
    label: 'Live', href: '/streaming',
    icon: 'M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4M5 5l1.5 1.5M19 5l-1.5 1.5',
  },
  {
    label: 'Profile', href: '/profiles',
    icon: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z',
  },
]

export default function MobileNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 lg:hidden"
      style={{ backgroundColor: 'rgba(9,9,9,0.95)', backdropFilter: 'blur(16px)', borderTop: '1px solid rgba(255,255,255,0.08)' }}
    >
      <div className="flex items-center justify-around h-14 px-2">
        {ITEMS.map(item => (
          <Link key={item.label} href={item.href}
            className="flex flex-col items-center gap-0.5 px-3 py-1 rounded-lg transition-all"
            style={{ color: 'rgba(255,255,255,0.3)' }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <path d={item.icon} />
            </svg>
            <span className="text-[8px] font-medium">{item.label}</span>
          </Link>
        ))}
      </div>
    </nav>
  )
}
