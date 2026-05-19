'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const CATEGORIES = [
  { icon: '🔐', title: 'Account', description: 'Login, security, and account settings', count: 12 },
  { icon: '💳', title: 'Billing', description: 'Payments, subscriptions, and refunds', count: 8 },
  { icon: '📱', title: 'Content', description: 'Uploading, editing, and managing content', count: 15 },
  { icon: '⚙️', title: 'Technical', description: 'Troubleshooting and system requirements', count: 10 },
  { icon: '🛡️', title: 'Safety', description: 'Privacy, reporting, and community safety', count: 6 },
  { icon: '🎨', title: 'Creator', description: 'Monetization, analytics, and growth', count: 9 },
]

const FAQS = [
  { q: 'How do I reset my password?', a: 'Go to Settings > Security > Change Password. If you forgot your password, use the "Forgot Password" link on the login page.' },
  { q: 'How do I earn money on 7963?', a: 'You can earn through tips, subscriptions, super chats during live streams, and brand sponsorships. Visit your Wallet page for details.' },
  { q: 'How does content moderation work?', a: 'All content is reviewed by AI for safety. Flagged content is reviewed by our moderation team within 24 hours.' },
  { q: 'Can I download my videos?', a: 'Yes, you can download your uploaded videos from your Content dashboard at any time.' },
  { q: 'How do I report a user?', a: 'Click the three dots on any user profile or content and select "Report". Our team will review it promptly.' },
]

export default function SupportPage() {
  const [search, setSearch] = useState('')
  const [openFaq, setOpenFaq] = useState<number | null>(null)

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-4xl mx-auto px-4 sm:px-8">
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Support Center</h1>
        <p className="text-[#8F8F8F] text-sm mb-8">Find help and get support</p>

        <div className="relative mb-10">
          <svg className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[#8F8F8F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search help articles..."
            className="w-full pl-10 pr-4 py-3 bg-[#111111] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-12">
          {CATEGORIES.map((cat, i) => (
            <motion.a
              key={cat.title}
              href={`/support?category=${cat.title.toLowerCase()}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5 hover:border-white/20 transition-all"
            >
              <span className="text-2xl block mb-3">{cat.icon}</span>
              <h3 className="text-sm font-semibold text-[#EAEAEA] mb-1">{cat.title}</h3>
              <p className="text-xs text-[#8F8F8F] mb-2">{cat.description}</p>
              <span className="text-[10px] text-[#8F8F8F]">{cat.count} articles</span>
            </motion.a>
          ))}
        </div>

        <h2 className="text-lg font-semibold text-[#EAEAEA] mb-4">Frequently Asked Questions</h2>
        <div className="space-y-2 mb-10">
          {FAQS.map((faq, i) => (
            <div key={i} className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden">
              <button
                onClick={() => setOpenFaq(openFaq === i ? null : i)}
                className="w-full px-5 py-4 flex items-center justify-between text-left"
              >
                <span className="text-sm text-[#EAEAEA] font-medium pr-4">{faq.q}</span>
                <svg
                  className={`w-4 h-4 text-[#8F8F8F] shrink-0 transition-transform ${openFaq === i ? 'rotate-180' : ''}`}
                  viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
                >
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </button>
              <AnimatePresence>
                {openFaq === i && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <p className="px-5 pb-4 text-sm text-[#8F8F8F] leading-relaxed">{faq.a}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </div>

        <div className="text-center">
          <p className="text-[#8F8F8F] text-sm mb-4">Still need help?</p>
          <a
            href="/support/ticket"
            className="inline-block px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all"
          >
            Contact Support
          </a>
        </div>
      </div>
    </div>
  )
}
