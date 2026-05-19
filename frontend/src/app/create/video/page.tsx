'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { uploadVideo } from '@/lib/api/social'
import { contentOptimize } from '@/lib/api/ai'
import { useDrafts, DragDropZone, LivePreview, AIAssistPanel } from '../_shared'

const CATEGORIES = ['Racing', 'MotoGP', 'Drift', 'Engineering', 'Telemetry', 'Sim Racing', 'Cycling', 'Hypercar', 'Freestyle']

export default function CreateVideoPage() {
  const { user } = useAuth()
  const router = useRouter()
  const { saveDraft, loadDraft } = useDrafts()
  const [form, setForm] = useState({ title: '', description: '', category: '', tags: '' })
  const [videoFile, setVideoFile] = useState<File | null>(null)
  const [videoThumb, setVideoThumb] = useState<File | null>(null)
  const [quality, setQuality] = useState('Auto')
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const [aiResult, setAiResult] = useState<any>(null)
  const [aiLoading, setAiLoading] = useState(false)

  const thumbRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const draft = loadDraft()
    if (draft?.videoForm) setForm(draft.videoForm)
    if (draft?.videoQuality) setQuality(draft.videoQuality)
  }, [loadDraft])

  useEffect(() => {
    const timer = setInterval(() => saveDraft({ videoForm: form, videoQuality: quality }), 5000)
    return () => clearInterval(timer)
  }, [form, quality, saveDraft])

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
        description: form.description,
        tags: form.tags ? form.tags.split(',').map(t => t.trim()).filter(Boolean) : undefined,
        category: form.category,
      })
      setAiResult(res)
    } catch { setAiResult(null) }
    finally { setAiLoading(false) }
  }, [form])

  const handleSubmit = async () => {
    if (!form.title.trim()) { showError('Title is required'); return }
    if (!videoFile) { showError('Select a video file'); return }
    setUploading(true)
    setUploadProgress(0)
    try {
      const progressInterval = setInterval(() => setUploadProgress(p => Math.min(p + 15, 90)), 500)
      await uploadVideo(form.title, form.description, form.category || 'general', videoFile)
      clearInterval(progressInterval)
      setUploadProgress(100)
      showSuccess('Video uploaded!')
      setForm({ title: '', description: '', category: '', tags: '' })
      setVideoFile(null); setVideoThumb(null)
    } catch { showError('Failed to upload video') }
    finally { setUploading(false); setUploadProgress(0) }
  }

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
            <div className="w-10 h-10 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-lg">🎥</div>
            <div>
              <h1 className="text-lg font-bold text-white">Upload Video</h1>
              <p className="text-xs text-white/40">MP4 up to 5GB with quality presets</p>
            </div>
          </div>
          <div className="space-y-4">
            <input type="text" placeholder="Video title" value={form.title} onChange={e => setForm(p => ({ ...p, title: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <textarea placeholder="Description..." value={form.description} onChange={e => setForm(p => ({ ...p, description: e.target.value }))} rows={3} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
            <LivePreview file={videoFile} type="video" />
            <div className="flex gap-3">
              <div className="flex-1">
                <DragDropZone onFile={setVideoFile} accept="video/mp4,video/quicktime,video/x-msvideo,video/webm" label="Drop MP4 or click (max 5GB)" file={videoFile} />
              </div>
              <button onClick={() => thumbRef.current?.click()} className="w-24 px-2 py-8 rounded-xl bg-white/[0.04] border border-dashed border-white/10 hover:border-white/20 text-white/40 hover:text-white/60 text-xs transition-all text-center">
                {videoThumb ? 'Thumb' : 'Thumbnail'}
              </button>
              <input ref={thumbRef} type="file" accept="image/*" className="hidden" onChange={e => setVideoThumb(e.target.files?.[0] || null)} />
            </div>
            <div className="flex gap-3">
              <select value={form.category} onChange={e => setForm(p => ({ ...p, category: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="">Category</option>
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
              <select value={quality} onChange={e => setQuality(e.target.value)} className="w-28 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="Auto">Auto</option>
                <option value="1080p">1080p</option>
                <option value="720p">720p</option>
                <option value="480p">480p</option>
              </select>
            </div>
            {uploading && (
              <div className="progress-bar">
                <div className="progress-bar-fill" style={{ width: `${uploadProgress}%` }} />
              </div>
            )}
            <div className="flex items-center justify-between pt-2">
              <AIAssistPanel onOptimize={handleAiAssist} loading={aiLoading} result={aiResult} />
              <button onClick={handleSubmit} disabled={uploading || !form.title.trim() || !videoFile} className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                {uploading ? `Uploading ${uploadProgress}%` : 'Upload Video'}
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
