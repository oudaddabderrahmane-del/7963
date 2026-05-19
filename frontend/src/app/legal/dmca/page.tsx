'use client'

import { useState } from 'react'
import apiClient from '@/lib/api/client'

export default function DmcaPage() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [description, setDescription] = useState('')
  const [infringingUrl, setInfringingUrl] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!name || !email || !description) return
    setSubmitting(true)
    try {
      await apiClient.post('/api/v1/legal/dmca', { name, email, description, infringing_url: infringingUrl })
      setSubmitted(true)
    } catch { /* ignore */ } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4 sm:px-8">
        <a href="/legal" className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6 inline-block">← Legal</a>
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">DMCA Policy</h1>
        <p className="text-[#8F8F8F] text-sm mb-2">Last updated: January 2026</p>

        <div className="space-y-6 mb-12">
          <div>
            <h2 className="text-lg font-semibold text-[#EAEAEA] mb-3">Copyright Infringement Notice</h2>
            <p className="text-sm text-[#8F8F8F] leading-relaxed">If you believe that content on 7963 infringes your copyright, please submit a notice containing: (1) your physical or electronic signature, (2) identification of the copyrighted work claimed to have been infringed, (3) identification of the infringing material and its location, (4) your contact information, (5) a statement of good faith belief, and (6) a statement of accuracy under penalty of perjury.</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold text-[#EAEAEA] mb-3">Takedown Procedure</h2>
            <p className="text-sm text-[#8F8F8F] leading-relaxed">Upon receiving a valid DMCA notice, we will promptly remove or disable access to the allegedly infringing content and notify the user who posted it. We will terminate the accounts of repeat infringers in appropriate circumstances.</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold text-[#EAEAEA] mb-3">Counter-Notice</h2>
            <p className="text-sm text-[#8F8F8F] leading-relaxed">If you believe your content was removed in error, you may submit a counter-notice containing: (1) your physical or electronic signature, (2) identification of the removed content, (3) a statement under penalty of perjury that the content was removed by mistake, and (4) your contact information. We will restore the content within 10-14 business days unless the original complainant files a court action.</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold text-[#EAEAEA] mb-3">Repeat Infringer Policy</h2>
            <p className="text-sm text-[#8F8F8F] leading-relaxed">Accounts that receive multiple DMCA strikes will be terminated. We reserve the right to terminate accounts at our discretion for egregious copyright infringement.</p>
          </div>
        </div>

        <h2 className="text-lg font-semibold text-[#EAEAEA] mb-4">Submit a DMCA Notice</h2>
        {submitted ? (
          <div className="p-6 bg-green-400/10 border border-green-400/20 rounded-2xl text-center">
            <p className="text-green-400 font-semibold mb-1">Notice Submitted</p>
            <p className="text-sm text-[#8F8F8F]">We will review your notice and respond within 48 hours.</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div><input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="Full Name" className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20" /></div>
            <div><input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="Email Address" className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20" /></div>
            <div><input type="url" value={infringingUrl} onChange={e => setInfringingUrl(e.target.value)} placeholder="URL of Infringing Content" className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20" /></div>
            <div><textarea value={description} onChange={e => setDescription(e.target.value)} placeholder="Description of the copyrighted work and infringement" rows={4} className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20 resize-none" /></div>
            <button type="submit" disabled={!name || !email || !description || submitting} className="px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] disabled:opacity-40 hover:bg-white transition-all">
              {submitting ? 'Submitting...' : 'Submit Notice'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
