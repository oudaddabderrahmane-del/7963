'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { startLiveStream, scheduleLiveStream } from '@/lib/api/social'
import { useDrafts } from '../_shared'

const CATEGORIES = ['Racing', 'MotoGP', 'Drift', 'Engineering', 'Telemetry', 'Sim Racing', 'Cycling', 'Hypercar', 'Freestyle']

export default function CreateLivePage() {
  const { user } = useAuth()
  const router = useRouter()
  const { saveDraft, loadDraft } = useDrafts()
  const [form, setForm] = useState({ title: '', description: '', category: '', privacy: 'public', scheduled_at: '', co_host: '', telemetry: false })
  const [liveKey, setLiveKey] = useState('')
  const [quality, setQuality] = useState('Auto')
  const [latency, setLatency] = useState('normal')
  const [uploading, setUploading] = useState(false)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')

  useEffect(() => {
    const draft = loadDraft()
    if (draft?.liveForm) setForm(draft.liveForm)
  }, [loadDraft])

  useEffect(() => {
    const timer = setInterval(() => saveDraft({ liveForm: form }), 5000)
    return () => clearInterval(timer)
  }, [form, saveDraft])

  const showSuccess = useCallback((msg: string) => {
    setSuccessMsg(msg)
    setTimeout(() => setSuccessMsg(''), 4000)
  }, [])

  const showError = useCallback((msg: string) => {
    setErrorMsg(msg)
    setTimeout(() => setErrorMsg(''), 4000)
  }, [])

  const handleStartLive = async () => {
    if (!form.title.trim()) { showError('Stream title is required'); return }
    setUploading(true)
    try {
      const stream = await startLiveStream({ title: form.title, description: form.description })
      setLiveKey(stream.stream_key || `7963-${Date.now()}`)
      showSuccess('Stream started! Key generated.')
    } catch { showError('Failed to start stream') }
    finally { setUploading(false) }
  }

  const handleSchedule = async () => {
    if (!form.title.trim()) { showError('Stream title is required'); return }
    if (!form.scheduled_at) { showError('Select a date/time'); return }
    setUploading(true)
    try {
      await scheduleLiveStream({ title: form.title, description: form.description, scheduled_at: form.scheduled_at, category: form.category })
      showSuccess('Live stream scheduled!')
    } catch { showError('Failed to schedule stream') }
    finally { setUploading(false) }
  }

  const copyKey = useCallback(() => {
    if (liveKey) navigator.clipboard.writeText(liveKey).then(() => showSuccess('Stream key copied!'))
  }, [liveKey, showSuccess])

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="grain-overlay" />
      <div className="max-w-[720px] mx-auto px-6">
        <button onClick={() => router.push('/create')} className="flex items-center gap-2 text-white/40 hover:text-white/70 text-xs mb-6 transition-all">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 18 9 12 15 6" /></svg>
          Back to Studio
        </button>
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-lg">🔴</div>
            <div>
              <h1 className="text-lg font-bold text-white">Go Live</h1>
              <p className="text-xs text-white/40">Stream in real-time to your audience</p>
            </div>
          </div>
          <div className="space-y-4">
            <input type="text" placeholder="Stream title" value={form.title} onChange={e => setForm(p => ({ ...p, title: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <textarea placeholder="Description..." value={form.description} onChange={e => setForm(p => ({ ...p, description: e.target.value }))} rows={2} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
            <div className="flex gap-3">
              <select value={form.category} onChange={e => setForm(p => ({ ...p, category: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="">Category</option>
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
              <select value={quality} onChange={e => setQuality(e.target.value)} className="w-24 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="Auto">Auto</option>
                <option value="1080p">1080p</option>
                <option value="720p">720p</option>
                <option value="480p">480p</option>
              </select>
              <select value={latency} onChange={e => setLatency(e.target.value)} className="w-32 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="ultra-low">Ultra Low</option>
                <option value="normal">Normal</option>
                <option value="high">High Quality</option>
              </select>
            </div>
            <select value={form.privacy} onChange={e => setForm(p => ({ ...p, privacy: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
              <option value="public">Public</option>
              <option value="private">Private</option>
            </select>
            {liveKey && (
              <div className="p-3 rounded-xl bg-white/[0.04] border border-white/10">
                <div className="flex items-center justify-between mb-1">
                  <p className="text-[10px] text-white/30 uppercase tracking-wider">Stream Key</p>
                  <button onClick={copyKey} className="text-[10px] text-white/40 hover:text-white/70 transition-colors">Copy</button>
                </div>
                <p className="text-sm font-mono text-white/80 break-all">{liveKey}</p>
              </div>
            )}
            <div className="flex gap-3 items-center">
              <input type="text" placeholder="Invite co-host (username)" value={form.co_host} onChange={e => setForm(p => ({ ...p, co_host: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
              <label className="flex items-center gap-2 text-xs text-white/40 cursor-pointer">
                <input type="checkbox" checked={form.telemetry} onChange={e => setForm(p => ({ ...p, telemetry: e.target.checked }))} className="accent-white" />
                Telemetry
              </label>
            </div>
            <div>
              <p className="text-[10px] text-white/30 uppercase tracking-wider mb-1">Schedule (optional)</p>
              <input type="datetime-local" value={form.scheduled_at} onChange={e => setForm(p => ({ ...p, scheduled_at: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm" />
            </div>
            <div className="flex gap-3 pt-2">
              <button onClick={handleStartLive} disabled={uploading || !form.title.trim()} className="flex-1 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                {uploading ? 'Starting...' : 'Go Live'}
              </button>
              <button onClick={handleSchedule} disabled={uploading || !form.title.trim() || !form.scheduled_at} className="flex-1 py-3 rounded-xl border border-white/10 text-white/50 hover:text-white hover:border-white/20 text-sm transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                Schedule Live
              </button>
            </div>
            {successMsg && <p className="text-sm text-white/70 mt-4">{successMsg}</p>}
            {errorMsg && <p className="text-sm text-white/40 mt-4">{errorMsg}</p>}
          </div>
        </motion.div>
      </div>
    </div>
  )
}
