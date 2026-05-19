'use client'

import { motion } from 'framer-motion'

const LINKS = [
  { href: '/legal/terms', icon: '📄', title: 'Terms of Service', description: 'Platform rules, account terms, and conditions of use' },
  { href: '/legal/privacy', icon: '🔒', title: 'Privacy Policy', description: 'How we collect, use, and protect your data' },
  { href: '/legal/dmca', icon: '⚖️', title: 'DMCA', description: 'Copyright infringement notices and takedown procedures' },
  { href: '/legal/guidelines', icon: '📋', title: 'Community Guidelines', description: 'Rules for respectful and safe participation' },
  { href: '/legal/cookie-policy', icon: '🍪', title: 'Cookie Policy', description: 'How we use cookies and similar technologies' },
]

export default function LegalPage() {
  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16 flex items-center justify-center">
      <div className="max-w-xl mx-auto px-4 sm:px-8 w-full">
        <div className="text-center mb-10">
          <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Legal</h1>
          <p className="text-sm text-[#8F8F8F]">Important documents and policies</p>
        </div>

        <div className="space-y-3">
          {LINKS.map((link, i) => (
            <motion.a
              key={link.href}
              href={link.href}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="flex items-center gap-4 p-5 bg-[#111111] border border-white/[0.08] rounded-2xl hover:border-white/20 transition-all"
            >
              <span className="text-2xl">{link.icon}</span>
              <div className="flex-1 min-w-0">
                <h3 className="text-sm font-semibold text-[#EAEAEA]">{link.title}</h3>
                <p className="text-xs text-[#8F8F8F] mt-0.5">{link.description}</p>
              </div>
              <svg className="w-4 h-4 text-[#8F8F8F] shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <polyline points="9 18 15 12 9 6" />
              </svg>
            </motion.a>
          ))}
        </div>
      </div>
    </div>
  )
}
