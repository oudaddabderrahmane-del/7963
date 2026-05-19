'use client'

import { useState, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { uploadShort } from '@/lib/api/social'
import { contentOptimize } from '@/lib/api/ai'
import { useDrafts, DragDropZone, LivePreview, AIAssistPanel } from '../_shared'

export default function CreateShortPage() {
  const { user } = useAuth()
  const router = useRouter()
  const { saveDraft, loadDraft } = useDrafts()
  const [form, setForm] = useState({ title: '', tags: '' })
  const [shortFile, setShortFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const [aiResult, setAiResult] = useState<any>(null)
  const [aiLoading, setAiLoading] = useState(false)

  useEffect(() => {
    const draft = loadDraft()
    if (draft?.shortForm) setForm(draft.shortForm)
    if (draft?.shortFile) setShortFile(draft.shortFile)
  }, [loadDraft])

  useEffect(() => {
    const timer = setInterval(() => saveDraft({ shortForm: form }), 5000)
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

  const handleAiAssist = useCallback(async () => {
    setAiLoading(true)
    try {
      const res = await contentOptimize({
        title: form.title,
        tags: form.tags ? form.tags.split(',').map(t => t.trim()).filter(Boolean) : undefined,
      })
      setAiResult(res)
    } catch { setAiResult(null) }
    finally { setAiLoading(false) }
  }, [form])

  const handleSubmit = async () => {
    if (!form.title.trim()) { showError('Title is required'); return }
    if (!shortFile) { showError('Select a short video'); return }
    setUploading(true)
    try {
      await uploadShort(form.title, shortFile, form.tags.split(',').map(t => t.trim()).filter(Boolean))
      showSuccess('Short uploaded!')
      setForm({ title: '', tags: '' })
      setShortFile(null)
    } catch { showError('Failed to upload short') }
    finally { setUploading(false) }
  }

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="grain-overlay" />
      <div className="max-w-[560px] mx-auto px-6">
        <button onClick={() => router.push('/create')} className="flex items-center gap-2 text-white/40 hover:text-white/70 text-xs mb-6 transition-all">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 18 9 12 15 6" /></svg>
          Back to Studio
        </button>
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-lg">📱</div>
            <div>
              <h1 className="text-lg font-bold text-white">Upload Short</h1>
              <p className="text-xs text-white/40">Vertical videos up to 60 seconds</p>
            </div>
          </div>
          <div className="space-y-4">
            <input type="text" placeholder="Short title" value={form.title} onChange={e => setForm(p => ({ ...p, title: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <LivePreview file={shortFile} type="short" />
            <div className="flex items-center gap-3 p-4 rounded-xl bg-white/[0.04] border border-dashed border-white/10">
              <div className="flex-1">
                <DragDropZone onFile={setShortFile} accept="video/mp4,video/quicktime,video/webm" label="Drop short or click (max 60s)" file={shortFile} />
              </div>
              <span className="text-[10px] text-white/25 font-mono">MAX 60s</span>
            </div>
            <input type="text" placeholder="Tags (comma separated)" value={form.tags} onChange={e => setForm(p => ({ ...p, tags: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <div className="flex items-center justify-between pt-2">
              <AIAssistPanel onOptimize={handleAiAssist} loading={aiLoading} result={aiResult} />
              <button onClick={handleSubmit} disabled={uploading || !form.title.trim() || !shortFile} className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                {uploading ? 'Uploading...' : 'Upload Short'}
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
