'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { createPost } from '@/lib/api/social'
import { uploadFile } from '@/lib/api/media'
import { contentOptimize } from '@/lib/api/ai'
import { useDrafts, DragDropZone, LivePreview, AIAssistPanel } from '../_shared'

const CATEGORIES = ['Racing', 'MotoGP', 'Drift', 'Engineering', 'Telemetry', 'Sim Racing', 'Cycling', 'Hypercar', 'Freestyle']

export default function CreatePostPage() {
  const { user } = useAuth()
  const router = useRouter()
  const { saveDraft, loadDraft, clearDraft } = useDrafts()
  const [form, setForm] = useState({ title: '', description: '', category: '', tags: '' })
  const [postImage, setPostImage] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const [aiResult, setAiResult] = useState<any>(null)
  const [aiLoading, setAiLoading] = useState(false)

  useEffect(() => {
    const draft = loadDraft()
    if (draft?.postForm) setForm(draft.postForm)
    if (draft?.postImage) setPostImage(draft.postImage)
  }, [loadDraft])

  useEffect(() => {
    const timer = setInterval(() => saveDraft({ postForm: form }), 5000)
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
    setUploading(true)
    try {
      let image_url = ''
      if (postImage) {
        const media = await uploadFile(postImage)
        image_url = media.id
      }
      await createPost({
        title: form.title,
        description: form.description,
        image_url,
        tags: form.tags.split(',').map(t => t.trim()).filter(Boolean),
        category: form.category || undefined,
      })
      showSuccess('Post published!')
      setForm({ title: '', description: '', category: '', tags: '' })
      setPostImage(null)
      clearDraft()
    } catch { showError('Failed to create post') }
    finally { setUploading(false) }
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
            <div className="w-10 h-10 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-lg">📝</div>
            <div>
              <h1 className="text-lg font-bold text-white">Create Post</h1>
              <p className="text-xs text-white/40">Share your thoughts with the community</p>
            </div>
          </div>
          <div className="space-y-4">
            <input type="text" placeholder="Post title" value={form.title} onChange={e => setForm(p => ({ ...p, title: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <textarea placeholder="Write your post..." value={form.description} onChange={e => setForm(p => ({ ...p, description: e.target.value }))} rows={4} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
            <LivePreview file={postImage} type="image" />
            <DragDropZone onFile={setPostImage} accept="image/*" label="Drop image or click to upload (max 10MB)" file={postImage} />
            <div className="flex gap-3">
              <select value={form.category} onChange={e => setForm(p => ({ ...p, category: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                <option value="">Category</option>
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <input type="text" placeholder="Tags (comma separated)" value={form.tags} onChange={e => setForm(p => ({ ...p, tags: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
            <div className="flex items-center justify-between pt-2">
              <AIAssistPanel onOptimize={handleAiAssist} loading={aiLoading} result={aiResult} />
              <button onClick={handleSubmit} disabled={uploading || !form.title.trim()} className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                {uploading ? 'Publishing...' : 'Publish Post'}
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
