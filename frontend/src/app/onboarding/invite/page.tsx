'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

export default function InvitePage() {
  const router = useRouter()
  const [email, setEmail] = useState('')
  const [sending, setSending] = useState(false)
  const [sent, setSent] = useState(false)
  const [copied, setCopied] = useState(false)

  const inviteLink = typeof window !== 'undefined' ? `${window.location.origin}/auth/register?ref=onboarding` : ''

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({ title: 'Join 7963', text: 'Join me on 7963 - the motorsport platform!', url: inviteLink })
      } catch { /* ignore */ }
    } else {
      await navigator.clipboard.writeText(inviteLink)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  const handleSendInvite = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!email) return
    setSending(true)
    try {
      await apiClient.post('/api/v1/invites', { email })
      setSent(true)
      setEmail('')
    } catch { /* ignore */ } finally {
      setSending(false)
    }
  }

  const handleComplete = () => {
    localStorage.removeItem('onboarding_profile')
    router.push('/feed')
  }

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
      <h1 className="text-2xl font-bold text-[#EAEAEA] mb-2">Invite friends</h1>
      <p className="text-[#8F8F8F] text-sm mb-8">Share 7963 with your friends</p>

      <div className="space-y-6 mb-10">
        <button
          onClick={handleShare}
          className="w-full p-4 bg-[#111111] border border-white/[0.08] rounded-2xl flex items-center gap-4 hover:border-white/20 transition-all"
        >
          <div className="w-10 h-10 rounded-full bg-white/[0.06] flex items-center justify-center text-lg">🔗</div>
          <div className="flex-1 text-left">
            <p className="text-sm font-medium text-[#EAEAEA]">{copied ? 'Copied!' : 'Share invite link'}</p>
            <p className="text-xs text-[#8F8F8F] mt-0.5">Send the link to your friends</p>
          </div>
        </button>

        <form onSubmit={handleSendInvite} className="space-y-3">
          <label className="block text-xs text-[#8F8F8F]">Invite via email</label>
          <div className="flex gap-2">
            <input
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="friend@email.com"
              className="flex-1 px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
            />
            <button
              type="submit"
              disabled={!email || sending}
              className="px-5 py-2.5 text-xs font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] disabled:opacity-40 hover:bg-white transition-all"
            >
              {sending ? 'Sending...' : 'Send'}
            </button>
          </div>
          {sent && <p className="text-xs text-green-400">Invite sent!</p>}
        </form>

        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-white/[0.08]" />
          </div>
          <div className="relative flex justify-center">
            <span className="bg-[#090909] px-3 text-xs text-[#8F8F8F]">or</span>
          </div>
        </div>

        <button
          onClick={handleComplete}
          className="w-full px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-white/[0.06] border border-white/10 text-[#EAEAEA] hover:bg-white/[0.1] transition-all"
        >
          Skip for now
        </button>
      </div>

      <button
        onClick={handleComplete}
        className="w-full px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all"
      >
        Complete
      </button>
    </motion.div>
  )
}
