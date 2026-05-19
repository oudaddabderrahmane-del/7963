'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

const CATEGORIES = ['Account', 'Billing', 'Content', 'Technical', 'Safety', 'Creator', 'Other']
const PRIORITIES = ['low', 'medium', 'high', 'urgent']

export default function TicketPage() {
  const [subject, setSubject] = useState('')
  const [category, setCategory] = useState('Account')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState('medium')
  const [attachment, setAttachment] = useState<File | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState(false)
  const [ticketNumber, setTicketNumber] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!subject || !description) return
    setSubmitting(true)
    setError(null)
    try {
      const formData = new FormData()
      formData.append('subject', subject)
      formData.append('category', category)
      formData.append('description', description)
      formData.append('priority', priority)
      if (attachment) formData.append('attachment', attachment)

      const { data } = await apiClient.post('/api/v1/support/tickets', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setTicketNumber(data.ticket_number || data.data?.ticket_number || 'TKT-' + Date.now())
      setSuccess(true)
    } catch {
      setError('Failed to submit ticket. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return (
      <div className="min-h-screen bg-[#090909] pt-24 pb-16 flex items-center justify-center">
        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="text-center max-w-md mx-auto px-4">
          <div className="w-16 h-16 rounded-full bg-green-400/10 flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-green-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="20 6 9 17 4 12" />
            </svg>
          </div>
          <h2 className="text-xl font-semibold text-[#EAEAEA] mb-2">Ticket Submitted</h2>
          <p className="text-[#8F8F8F] text-sm mb-2">Your support ticket has been created.</p>
          <p className="text-lg font-bold text-[#EAEAEA] mb-6">{ticketNumber}</p>
          <p className="text-xs text-[#8F8F8F] mb-6">We will respond within 24 hours.</p>
          <a href="/support" className="inline-block px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all">
            Back to Support
          </a>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-2xl mx-auto px-4 sm:px-8">
        <a href="/support" className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6 inline-block">
          ← Back to Support
        </a>
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Contact Support</h1>
        <p className="text-[#8F8F8F] text-sm mb-8">Fill out the form below and we&apos;ll get back to you</p>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-xs text-[#8F8F8F] mb-2">Subject</label>
            <input
              type="text"
              value={subject}
              onChange={e => setSubject(e.target.value)}
              placeholder="Brief description of your issue"
              className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-[#8F8F8F] mb-2">Category</label>
              <select
                value={category}
                onChange={e => setCategory(e.target.value)}
                className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm focus:outline-none focus:border-white/20"
              >
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs text-[#8F8F8F] mb-2">Priority</label>
              <select
                value={priority}
                onChange={e => setPriority(e.target.value)}
                className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm focus:outline-none focus:border-white/20"
              >
                {PRIORITIES.map(p => <option key={p} value={p} className="capitalize">{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs text-[#8F8F8F] mb-2">Description</label>
            <textarea
              value={description}
              onChange={e => setDescription(e.target.value)}
              placeholder="Describe your issue in detail..."
              rows={6}
              className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20 resize-none"
            />
          </div>

          <div>
            <label className="block text-xs text-[#8F8F8F] mb-2">Attachment (optional)</label>
            <label className="flex items-center gap-3 px-4 py-3 bg-white/[0.04] border border-white/[0.08] rounded-xl cursor-pointer hover:border-white/20 transition-all">
              <svg className="w-5 h-5 text-[#8F8F8F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21.44 11.05l-9.19 9.19a6 6 0 01-8.49-8.49l9.19-9.19a4 4 0 015.66 5.66l-9.2 9.19a2 2 0 01-2.83-2.83l8.49-8.48" />
              </svg>
              <span className="text-sm text-[#8F8F8F]">{attachment ? attachment.name : 'Upload a file'}</span>
              <input type="file" className="hidden" onChange={e => setAttachment(e.target.files?.[0] || null)} />
            </label>
          </div>

          {error && <p className="text-sm text-red-400">{error}</p>}

          <button
            type="submit"
            disabled={!subject || !description || submitting}
            className="w-full px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] disabled:opacity-40 hover:bg-white transition-all"
          >
            {submitting ? 'Submitting...' : 'Submit Ticket'}
          </button>
        </form>
      </div>
    </div>
  )
}
