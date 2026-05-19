'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const DRAFT_KEY = '7963_create_draft'

export function useDrafts() {
  const saveDraft = useCallback((data: any) => {
    try {
      localStorage.setItem(DRAFT_KEY, JSON.stringify({ ...data, savedAt: Date.now() }))
    } catch { /* noop */ }
  }, [])
  const loadDraft = useCallback(() => {
    try {
      const raw = localStorage.getItem(DRAFT_KEY)
      return raw ? JSON.parse(raw) : null
    } catch { return null }
  }, [])
  const clearDraft = useCallback(() => {
    try { localStorage.removeItem(DRAFT_KEY) } catch { /* noop */ }
  }, [])
  return { saveDraft, loadDraft, clearDraft }
}

// Retry Queue System
export interface FailedUpload {
  id: string
  type: 'post' | 'video' | 'short' | 'live'
  title: string
  error: string
  timestamp: number
  retry: () => Promise<void>
}

const retryQueue: FailedUpload[] = []
const retryListeners: Set<() => void> = new Set()

export function addToRetryQueue(item: FailedUpload) {
  retryQueue.push(item)
  retryListeners.forEach(fn => fn())
}

export function clearRetryQueue() {
  retryQueue.length = 0
  retryListeners.forEach(fn => fn())
}

export function useRetryQueue() {
  const [items, setItems] = useState<FailedUpload[]>([...retryQueue])
  useEffect(() => {
    const update = () => setItems([...retryQueue])
    retryListeners.add(update)
    return () => { retryListeners.delete(update) }
  }, [])
  return items
}

// Chunk upload helper
export async function uploadInChunks(file: File, url: string, chunkSize = 5 * 1024 * 1024, onProgress?: (pct: number) => void) {
  const totalChunks = Math.ceil(file.size / chunkSize)
  const uploadId = `${Date.now()}-${Math.random().toString(36).slice(2)}`
  for (let i = 0; i < totalChunks; i++) {
    const start = i * chunkSize
    const end = Math.min(start + chunkSize, file.size)
    const chunk = file.slice(start, end)
    const form = new FormData()
    form.append('file', chunk)
    form.append('upload_id', uploadId)
    form.append('chunk_index', String(i))
    form.append('total_chunks', String(totalChunks))
    form.append('original_name', file.name)
    const res = await fetch(url, { method: 'POST', body: form })
    if (!res.ok) throw new Error(`Chunk ${i + 1}/${totalChunks} failed`)
    onProgress?.(Math.round(((i + 1) / totalChunks) * 100))
  }
  return uploadId
}

const FORMAT_LABELS: Record<string, string> = {
  'image/jpeg': 'JPG',
  'image/png': 'PNG',
  'image/webp': 'WebP',
  'video/mp4': 'MP4',
  'video/quicktime': 'MOV',
  'video/webm': 'WebM',
  'video/x-msvideo': 'AVI',
}

const SIZE_LIMITS: Record<string, number> = {
  image: 10 * 1024 * 1024,
  video: 5 * 1024 * 1024 * 1024,
  short: 5 * 1024 * 1024 * 1024,
}

export function DragDropZone({ onFile, accept, label, file, multiple, maxSize, mediaType }: {
  onFile: (f: File | null) => void
  accept: string
  label: string
  file: File | null
  multiple?: boolean
  maxSize?: number
  mediaType?: 'image' | 'video' | 'short'
}) {
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  const allowedFormats = accept.split(',').map(a => a.trim())

  const validateFile = useCallback((f: File): boolean => {
    setError('')
    const isFormatOk = allowedFormats.some(a => {
      if (a.endsWith('/*')) return f.type.startsWith(a.replace('/*', '/'))
      return f.type === a || f.name.endsWith(a.replace('video/', '.').replace('image/', '.'))
    })
    if (!isFormatOk) {
      const exts = allowedFormats.map(a => a.split('/').pop()?.replace('*', '')).filter(Boolean).join(', ')
      setError(`Invalid format. Accepted: ${exts}`)
      return false
    }
    const limit = maxSize || (mediaType === 'image' ? 10 * 1024 * 1024 : 5 * 1024 * 1024 * 1024)
    if (f.size > limit) {
      const maxMB = (limit / 1024 / 1024).toFixed(0)
      setError(`File too large. Max ${maxMB}MB`)
      return false
    }
    return true
  }, [allowedFormats, maxSize, mediaType])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f && validateFile(f)) onFile(f)
  }, [validateFile, onFile])

  const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0] || null
    if (f && validateFile(f)) onFile(f)
  }, [validateFile, onFile])

  const acceptedExts = allowedFormats
    .map(a => a.split('/').pop()?.replace('*', ''))
    .filter(Boolean)
    .join(', ')

  return (
    <div>
      <div
        onDragOver={e => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={`w-full px-4 py-8 rounded-xl border-2 border-dashed text-sm text-center transition-all cursor-pointer ${
          dragging
            ? 'border-white/40 bg-white/[0.08] text-white/70 shadow-[0_0_30px_rgba(255,255,255,0.05)]'
            : error
              ? 'border-red-500/40 bg-red-500/[0.04] text-red-400/60'
              : 'border-white/10 hover:border-white/20 text-white/40 hover:text-white/60 hover:shadow-[0_0_30px_rgba(255,255,255,0.03)]'
        }`}
      >
        {file ? (
          <div className="flex flex-col items-center gap-1">
            <span className="text-white/70 font-medium">{file.name}</span>
            <span className="text-[10px] text-white/30">{(file.size / 1024 / 1024).toFixed(1)}MB</span>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/30">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" /><polyline points="17 8 12 3 7 8" /><line x1="12" y1="3" x2="12" y2="15" />
            </svg>
            <span>{label}</span>
            <span className="text-[10px] text-white/20">{acceptedExts}</span>
          </div>
        )}
        <input ref={inputRef} type="file" accept={accept} className="hidden" multiple={multiple} onChange={handleChange} />
      </div>
      {error && (
        <motion.p initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} className="text-[11px] text-red-400/70 mt-1.5">
          {error}
        </motion.p>
      )}
      {file && !error && (
        <p className="text-[10px] text-white/20 mt-1">{file.type ? (FORMAT_LABELS[file.type] || file.type.split('/').pop()) : 'Unknown format'}</p>
      )}
    </div>
  )
}

export function LivePreview({ file, type }: { file: File | null; type: 'image' | 'video' | 'short' | 'live' }) {
  const [url, setUrl] = useState<string | null>(null)
  useEffect(() => {
    if (!file) { setUrl(null); return }
    const u = URL.createObjectURL(file)
    setUrl(u)
    return () => URL.revokeObjectURL(u)
  }, [file])
  if (!url) return null
  if (type === 'image') return (
    <div className="relative">
      <img src={url} alt="preview" className="w-full max-h-48 object-contain rounded-xl bg-black/50" />
      <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-black/60 text-[9px] text-white/50">Preview</div>
    </div>
  )
  if (type === 'short') return (
    <div className="flex justify-center">
      <div className="relative w-28 h-48 rounded-2xl border-2 border-white/10 overflow-hidden bg-black shadow-[0_0_30px_rgba(255,255,255,0.03)]">
        <video src={url} controls className="w-full h-full object-cover" />
        <div className="absolute top-1 left-1 px-1.5 py-0.5 rounded bg-black/60 text-[8px] text-white/60">Preview</div>
      </div>
    </div>
  )
  if (type === 'live') return (
    <div className="relative">
      <img src={url} alt="stream thumbnail" className="w-full max-h-48 object-contain rounded-xl bg-black/50" />
      <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-red-500/70 text-[9px] text-white font-semibold">LIVE</div>
      <div className="absolute bottom-2 right-2 px-2 py-0.5 rounded bg-black/60 text-[9px] text-white/50">Thumbnail</div>
    </div>
  )
  return (
    <div className="relative">
      <video src={url} controls className="w-full max-h-48 object-contain rounded-xl bg-black/50" />
      <div className="absolute top-2 left-2 px-2 py-0.5 rounded bg-black/60 text-[9px] text-white/50">Preview</div>
    </div>
  )
}

export function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-xl bg-white/[0.04] ${className}`} />
}

export function AIAssistPanel({ onOptimize, loading, result }: {
  onOptimize: () => void
  loading: boolean
  result: any
}) {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        onClick={() => { setOpen(!open); if (!open) onOptimize() }}
        disabled={loading}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all hover:border-white/20"
      >
        <span className={loading ? 'animate-pulse' : ''}>{loading ? 'Analyzing...' : '\u2728 AI Assist'}</span>
      </button>
      <AnimatePresence>
        {open && result && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.95 }}
            transition={{ duration: 0.2 }}
            className="absolute top-full right-0 mt-2 w-72 p-4 rounded-xl bg-white/[0.06] border border-white/10 backdrop-blur-xl z-10 space-y-2 text-xs shadow-[0_0_40px_rgba(0,0,0,0.3)]"
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="text-[10px]">\u2728</span>
              <p className="text-white/40 uppercase tracking-wider text-[10px] font-semibold">AI Suggestions</p>
            </div>
            {result.optimized_title && <p className="text-white/80"><span className="text-white/40">Title:</span> {result.optimized_title}</p>}
            {result.optimized_description && <p className="text-white/80"><span className="text-white/40">Desc:</span> {result.optimized_description}</p>}
            {result.suggested_tags?.length > 0 && (
              <div><span className="text-white/40">Tags:</span>
                <div className="flex flex-wrap gap-1 mt-1">
                  {result.suggested_tags.slice(0, 5).map((t: string) => (
                    <span key={t} className="px-1.5 py-0.5 rounded bg-white/[0.06] text-[10px] text-white/60">#{t}</span>
                  ))}
                </div>
              </div>
            )}
            {result.category_suggestion && <p className="text-white/80"><span className="text-white/40">Category:</span> {result.category_suggestion}</p>}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export function UploadProgress({ progress }: { progress: number }) {
  return (
    <div className="progress-bar">
      <motion.div
        className="progress-bar-fill"
        initial={{ width: 0 }}
        animate={{ width: `${progress}%` }}
        transition={{ duration: 0.3, ease: 'easeOut' }}
      />
      <span className="absolute inset-0 flex items-center justify-center text-[10px] text-white/40 font-mono">
        {progress}%
      </span>
    </div>
  )
}

export function RetryBar({ items, onRetry }: { items: { id: string; title: string; type: string; error: string }[]; onRetry: (id: string) => void }) {
  if (items.length === 0) return null
  return (
    <div className="mb-4 p-3 rounded-xl bg-red-500/[0.06] border border-red-500/20 space-y-2">
      <p className="text-[10px] text-red-400/60 uppercase tracking-wider font-semibold">Failed Uploads</p>
      {items.map(item => (
        <div key={item.id} className="flex items-center justify-between">
          <div className="min-w-0 flex-1">
            <p className="text-xs text-white/60 truncate">{item.title}</p>
            <p className="text-[10px] text-red-400/50 truncate">{item.error}</p>
          </div>
          <button onClick={() => onRetry(item.id)} className="shrink-0 ml-3 px-3 py-1.5 rounded-lg bg-white/[0.06] border border-white/10 text-white/60 hover:text-white hover:border-white/20 text-[10px] transition-all">
            Retry
          </button>
        </div>
      ))}
    </div>
  )
}

// ─── Creator Intelligence Layer ─────────────────────────────────────────

const DRAFT_VERSIONS_KEY = '7963_draft_versions'

export function useDraftHistory() {
  const getVersions = useCallback(() => {
    try {
      const raw = localStorage.getItem(DRAFT_VERSIONS_KEY)
      return raw ? JSON.parse(raw) : []
    } catch { return [] }
  }, [])
  const saveVersion = useCallback((version: any) => {
    try {
      const versions = getVersions()
      versions.push({ ...version, savedAt: Date.now(), version: versions.length + 1 })
      if (versions.length > 10) versions.shift()
      localStorage.setItem(DRAFT_VERSIONS_KEY, JSON.stringify(versions))
    } catch { /* noop */ }
  }, [getVersions])
  const restoreVersion = useCallback((index: number) => {
    const versions = getVersions()
    return versions[index] || null
  }, [getVersions])
  const clearVersions = useCallback(() => {
    try { localStorage.removeItem(DRAFT_VERSIONS_KEY) } catch { /* noop */ }
  }, [])
  return { getVersions, saveVersion, restoreVersion, clearVersions }
}

export function PrePublishScore({ score, loading, onRefresh }: {
  score: { viral_probability: number; predicted_reach: string; engagement_prediction: string; suggestions: string[]; score: number } | null
  loading: boolean
  onRefresh: () => void
}) {
  const [open, setOpen] = useState(false)
  if (!open) return (
    <button onClick={() => { setOpen(true); onRefresh() }} disabled={loading} className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all">
      <span>{loading ? 'Scoring...' : '📊 Pre-Publish Score'}</span>
    </button>
  )
  return (
    <div className="p-4 rounded-xl bg-white/[0.04] border border-white/10 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">Creator Score</p>
        <div className="flex gap-2">
          <button onClick={onRefresh} disabled={loading} className="text-[10px] text-white/30 hover:text-white/60 transition-colors">Refresh</button>
          <button onClick={() => setOpen(false)} className="text-[10px] text-white/30 hover:text-white/60 transition-colors">Close</button>
        </div>
      </div>
      {loading ? (
        <div className="space-y-2"><Skeleton className="h-4 w-full" /><Skeleton className="h-4 w-3/4" /><Skeleton className="h-4 w-5/6" /></div>
      ) : score ? (
        <>
          <div className="flex items-center gap-3">
            <div className="flex-1">
              <div className="flex justify-between text-xs mb-1"><span className="text-white/40">Score</span><span className="text-white font-mono">{score.score}/100</span></div>
              <div className="h-1.5 rounded-full bg-white/[0.06] overflow-hidden"><motion.div initial={{ width: 0 }} animate={{ width: `${score.score}%` }} className="h-full rounded-full bg-white/60" /></div>
            </div>
          </div>
          <div className="grid grid-cols-3 gap-2">
            <div className="p-2 rounded-lg bg-white/[0.03] text-center">
              <p className="text-[18px] font-bold font-mono text-white/80">{score.viral_probability}%</p>
              <p className="text-[9px] text-white/30">Viral Prob</p>
            </div>
            <div className="p-2 rounded-lg bg-white/[0.03] text-center">
              <p className="text-[18px] font-bold font-mono text-white/80 capitalize">{score.predicted_reach}</p>
              <p className="text-[9px] text-white/30">Reach</p>
            </div>
            <div className="p-2 rounded-lg bg-white/[0.03] text-center">
              <p className="text-[18px] font-bold font-mono text-white/80 capitalize">{score.engagement_prediction}</p>
              <p className="text-[9px] text-white/30">Engagement</p>
            </div>
          </div>
          {score.suggestions.length > 0 && (
            <div className="space-y-1">
              <p className="text-[10px] text-white/30 uppercase tracking-wider">Suggestions</p>
              {score.suggestions.map((s: string, i: number) => (
                <p key={i} className="text-[11px] text-white/60 flex items-start gap-1.5"><span className="text-white/30 mt-0.5">✔</span>{s}</p>
              ))}
            </div>
          )}
        </>
      ) : (
        <p className="text-xs text-white/30">Enter content details to score</p>
      )}
    </div>
  )
}

export function SmartTitleOptimizer({ onOptimize, loading, result }: {
  onOptimize: () => void
  loading: boolean
  result: { seo_title: string; viral_title: string; short_title: string; premium_title: string } | null
}) {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        onClick={() => { setOpen(!open); if (!open) onOptimize() }}
        disabled={loading}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all"
      >
        <span>{loading ? 'Generating...' : '✨ Optimize Title'}</span>
      </button>
      <AnimatePresence>
        {open && result && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.95 }}
            className="absolute top-full right-0 mt-2 w-80 p-4 rounded-xl bg-white/[0.06] border border-white/10 backdrop-blur-xl z-10 space-y-2 text-xs shadow-[0_0_40px_rgba(0,0,0,0.3)]"
          >
            <p className="text-white/40 uppercase tracking-wider text-[10px] font-semibold mb-2">Title Options</p>
            {[
              { label: 'SEO', value: result.seo_title },
              { label: 'Viral', value: result.viral_title },
              { label: 'Short', value: result.short_title },
              { label: 'Premium', value: result.premium_title },
            ].map(({ label, value }) => (
              <div key={label} className="flex items-start gap-2 p-2 rounded-lg bg-white/[0.03] hover:bg-white/[0.05] cursor-pointer transition-all" onClick={() => { navigator.clipboard.writeText(value) }}>
                <span className="text-[10px] text-white/40 font-semibold uppercase w-12 shrink-0">{label}</span>
                <span className="text-white/80 flex-1">{value}</span>
                <span className="text-[8px] text-white/20 shrink-0">Copy</span>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export function AutoThumbnailAI({ onGenerate, loading, thumbnails }: {
  onGenerate: () => void
  loading: boolean
  thumbnails: { url: string; style: string; score: number }[] | null
}) {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        onClick={() => { setOpen(!open); if (!open) onGenerate() }}
        disabled={loading}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all"
      >
        <span>{loading ? 'Generating...' : '🖼 Generate Thumbnail'}</span>
      </button>
      <AnimatePresence>
        {open && thumbnails && thumbnails.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.95 }}
            className="absolute top-full right-0 mt-2 w-72 p-4 rounded-xl bg-white/[0.06] border border-white/10 backdrop-blur-xl z-10 space-y-2"
          >
            <p className="text-white/40 uppercase tracking-wider text-[10px] font-semibold mb-2">AI Thumbnails</p>
            <div className="grid grid-cols-3 gap-2">
              {thumbnails.map((t, i) => (
                <div key={i} className="relative group cursor-pointer rounded-lg overflow-hidden border border-white/10">
                  <div className="aspect-video bg-white/[0.06] flex items-center justify-center">
                    {t.url ? (
                      <img src={t.url} alt="" className="w-full h-full object-cover" />
                    ) : (
                      <span className="text-[18px]">{['🎬','🏎️','✨'][i]}</span>
                    )}
                  </div>
                  <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                    <span className="text-[9px] text-white font-medium">{t.style}</span>
                  </div>
                  <p className="text-[8px] text-white/30 text-center py-0.5">{t.style} {t.score}%</p>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export function BestPostTimeDisplay({ data, loading }: {
  data: { best_time: string; best_day: string; best_category: string; reason: string; audience_active_hours: string } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-20 w-full" />
  if (!data) return null
  return (
    <div className="p-3 rounded-xl bg-white/[0.03] border border-white/10 space-y-2">
      <p className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">Best Post Time</p>
      <div className="flex items-end gap-3">
        <div className="text-center">
          <p className="text-xl font-bold font-mono text-white/90">{data.best_time}</p>
          <p className="text-[9px] text-white/30">{data.best_day}</p>
        </div>
        <div className="flex-1 text-[10px] text-white/40 leading-relaxed">
          <p>{data.reason}</p>
          <p className="text-white/30 mt-0.5">Active hours: {data.audience_active_hours}</p>
        </div>
      </div>
    </div>
  )
}

export function HashtagEngine({ onGenerate, loading, hashtags }: {
  onGenerate: () => void
  loading: boolean
  hashtags: { tag: string; score: number; volume: string }[] | null
}) {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative">
      <button
        onClick={() => { setOpen(!open); if (!open) onGenerate() }}
        disabled={loading}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all"
      >
        <span>{loading ? 'Generating...' : '# Hashtag Engine'}</span>
      </button>
      <AnimatePresence>
        {open && hashtags && hashtags.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.95 }}
            className="absolute top-full right-0 mt-2 w-72 p-4 rounded-xl bg-white/[0.06] border border-white/10 backdrop-blur-xl z-10 space-y-2"
          >
            <p className="text-white/40 uppercase tracking-wider text-[10px] font-semibold mb-2">Top Hashtags</p>
            <div className="space-y-1.5">
              {hashtags.map((h, i) => (
                <div key={h.tag} className="flex items-center gap-2 p-2 rounded-lg bg-white/[0.03]">
                  <span className="text-[10px] text-white/20 w-4">{i + 1}</span>
                  <span className="text-xs text-white/80 flex-1">#{h.tag}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-[9px] text-white/30">{h.volume}</span>
                    <div className="w-12 h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
                      <div className="h-full rounded-full bg-white/50" style={{ width: `${h.score}%` }} />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export function CreatorHealth({ data, loading }: {
  data: { upload_consistency: number; audience_retention: number; engagement_quality: number; growth_score: number; tips: string[] } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-32 w-full" />
  if (!data) return null
  const metrics = [
    { label: 'Upload', value: data.upload_consistency, color: 'bg-blue-400/80' },
    { label: 'Retention', value: data.audience_retention, color: 'bg-green-400/80' },
    { label: 'Engagement', value: data.engagement_quality, color: 'bg-purple-400/80' },
    { label: 'Growth', value: data.growth_score, color: 'bg-amber-400/80' },
  ]
  return (
    <div className="space-y-3">
      <h4 className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">Creator Health</h4>
      {metrics.map(m => (
        <div key={m.label} className="flex items-center gap-2">
          <span className="text-[10px] text-white/40 w-16 shrink-0">{m.label}</span>
          <div className="flex-1 h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
            <motion.div initial={{ width: 0 }} animate={{ width: `${m.value}%` }} className={`h-full rounded-full ${m.color}`} />
          </div>
          <span className="text-[10px] font-mono text-white/50 w-8 text-right">{m.value}%</span>
        </div>
      ))}
      {data.tips.length > 0 && (
        <div className="pt-2 space-y-1">
          <p className="text-[9px] text-white/30 uppercase tracking-wider">AI Tips</p>
          {data.tips.map((tip, i) => (
            <p key={i} className="text-[10px] text-white/50 flex items-start gap-1.5">
              <span className="text-amber-400/70 mt-0.5">💡</span>{tip}
            </p>
          ))}
        </div>
      )}
    </div>
  )
}

export function SmartDraftHistory({ versions, onRestore, onClear }: {
  versions: { title?: string; version: number; savedAt: number }[]
  onRestore: (index: number) => void
  onClear: () => void
}) {
  const [open, setOpen] = useState(false)
  if (versions.length === 0) return null
  return (
    <div className="relative">
      <button onClick={() => setOpen(!open)} className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/50 hover:text-white/70 text-xs transition-all">
        <span>📁 Draft History ({versions.length})</span>
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.95 }}
            className="absolute top-full left-0 mt-2 w-64 p-3 rounded-xl bg-white/[0.06] border border-white/10 backdrop-blur-xl z-10 space-y-1"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">Draft Versions</p>
              <button onClick={onClear} className="text-[9px] text-white/20 hover:text-white/50 transition-colors">Clear All</button>
            </div>
            {versions.slice().reverse().map((v, i) => (
              <div key={v.savedAt} className="flex items-center justify-between p-2 rounded-lg hover:bg-white/[0.03] transition-all">
                <div className="min-w-0 flex-1">
                  <p className="text-[11px] text-white/70 truncate">v{v.version}{v.title ? `: ${v.title}` : ''}</p>
                  <p className="text-[8px] text-white/20">{new Date(v.savedAt).toLocaleString()}</p>
                </div>
                <button onClick={() => onRestore(versions.length - 1 - i)} className="shrink-0 ml-2 px-2 py-1 rounded bg-white/[0.06] text-[9px] text-white/40 hover:text-white/70 transition-all">Restore</button>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export function DuplicationWarning({ data, loading }: {
  data: { is_duplicate: boolean; similarity_score: number; similar_content: { id: string; title: string; similarity: number }[]; warning: string | null } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-12 w-full" />
  if (!data || !data.is_duplicate) return null
  return (
    <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} className="p-3 rounded-xl bg-amber-500/[0.06] border border-amber-500/20 space-y-2">
      <div className="flex items-center gap-2">
        <span className="text-amber-400/80 text-xs">⚠️</span>
        <p className="text-[10px] text-amber-400/70 uppercase tracking-wider font-semibold">Content Duplication Detected</p>
      </div>
      {data.warning && <p className="text-[11px] text-amber-300/60">{data.warning}</p>}
      {data.similar_content.length > 0 && (
        <div className="space-y-1">
          {data.similar_content.map(sc => (
            <div key={sc.id} className="flex items-center justify-between text-[10px]">
              <span className="text-white/50 truncate">{sc.title}</span>
              <span className="text-amber-400/60 font-mono ml-2">{Math.round(sc.similarity * 100)}% match</span>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  )
}

export function QualityCheck({ data, loading }: {
  data: { quality_score: number; resolution_ok: boolean; brightness_ok: boolean; audio_ok: boolean; thumbnail_ok: boolean; issues: string[] } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-16 w-full" />
  if (!data) return null
  const checks = [
    { label: 'Resolution', ok: data.resolution_ok },
    { label: 'Brightness', ok: data.brightness_ok },
    { label: 'Audio', ok: data.audio_ok },
    { label: 'Thumbnail', ok: data.thumbnail_ok },
  ]
  return (
    <div className="p-3 rounded-xl bg-white/[0.03] border border-white/10 space-y-2">
      <div className="flex items-center justify-between">
        <p className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">Quality Check</p>
        <span className="text-sm font-bold font-mono text-white/80">{data.quality_score}%</span>
      </div>
      <div className="h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
        <motion.div initial={{ width: 0 }} animate={{ width: `${data.quality_score}%` }} className="h-full rounded-full bg-green-400/70" />
      </div>
      <div className="grid grid-cols-2 gap-1">
        {checks.map(c => (
          <div key={c.label} className="flex items-center gap-1.5 text-[10px]">
            <span className={c.ok ? 'text-green-400/70' : 'text-red-400/70'}>{c.ok ? '✓' : '✗'}</span>
            <span className="text-white/40">{c.label}</span>
          </div>
        ))}
      </div>
      {data.issues.length > 0 && (
        <div className="space-y-0.5">
          {data.issues.map((issue, i) => (
            <p key={i} className="text-[9px] text-red-400/60">• {issue}</p>
          ))}
        </div>
      )}
    </div>
  )
}

// ─── Creator Growth Engine ─────────────────────────────────────────────

export function DailyMissions({ missions, loading, onClaim }: {
  missions: { id: string; title: string; description: string; xp: number; completed: boolean; progress?: { current: number; target: number } }[]
  loading: boolean
  onClaim: (id: string) => void
}) {
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-xs text-white/30 uppercase tracking-wider font-semibold">Daily Missions</p>
        <p className="text-[10px] text-white/20">{missions.filter(m => m.completed).length}/{missions.length} done</p>
      </div>
      {loading ? (
        <div className="flex gap-3 overflow-x-auto pb-1">
          {[1,2,3].map(i => <Skeleton key={i} className="h-24 w-48 shrink-0" />)}
        </div>
      ) : (
        <div className="flex gap-3 overflow-x-auto pb-1 scrollbar-thin">
          {missions.map(m => (
            <motion.div
              key={m.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              className={`shrink-0 w-48 p-3 rounded-xl border transition-all ${
                m.completed
                  ? 'bg-green-500/[0.06] border-green-500/20'
                  : 'bg-white/[0.03] border-white/10'
              }`}
            >
              <div className="flex items-start justify-between mb-1">
                <p className={`text-xs font-semibold ${m.completed ? 'text-green-400/80' : 'text-white/70'}`}>{m.title}</p>
                <span className={`text-[10px] font-mono font-bold ${m.completed ? 'text-green-400/60' : 'text-white/30'}`}>+{m.xp}XP</span>
              </div>
              <p className="text-[10px] text-white/40 leading-relaxed mb-2">{m.description}</p>
              {m.progress && (
                <div className="flex items-center gap-2 mb-2">
                  <div className="flex-1 h-1 rounded-full bg-white/[0.06] overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${(m.progress.current / m.progress.target) * 100}%` }}
                      className="h-full rounded-full bg-white/40"
                    />
                  </div>
                  <span className="text-[8px] text-white/30 font-mono">{m.progress.current}/{m.progress.target}</span>
                </div>
              )}
              {m.completed ? (
                <div className="flex items-center gap-1 text-[10px] text-green-400/60">
                  <span>✓</span> Claimed
                </div>
              ) : (
                <button
                  onClick={(e) => { e.stopPropagation(); onClaim(m.id) }}
                  className="w-full py-1.5 rounded-lg bg-white/[0.06] border border-white/10 text-[10px] text-white/50 hover:text-white/70 hover:border-white/20 transition-all"
                >
                  Claim Reward
                </button>
              )}
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}

const LEVEL_TITLES: Record<string, string> = {
  beginner: 'Beginner Rider',
  'semi-pro': 'Semi-Pro Rider',
  pro: 'Pro Rider',
  elite: 'Elite Rider',
  legend: 'Legend Rider',
}

const LEVEL_ICONS: Record<string, string> = {
  beginner: '\u{1F3C1}',
  'semi-pro': '\u{1F525}',
  pro: '\u{1F451}',
  elite: '\u{2B50}',
  legend: '\u{1F31F}',
}

export function CreatorLevel({ data, loading }: {
  data: { level: number; title: string; xp: number; xpToNext: number; rank: string } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-14 w-full" />
  if (!data) return null
  const pct = data.xpToNext > 0 ? Math.min((data.xp / data.xpToNext) * 100, 100) : 100
  const icon = LEVEL_ICONS[data.rank] || '\u{1F3C1}'
  const rankLabel = LEVEL_TITLES[data.rank] || data.title
  return (
    <div className="flex items-center gap-3 p-3 rounded-xl bg-white/[0.03] border border-white/10">
      <div className="w-10 h-10 rounded-xl bg-white/[0.06] flex items-center justify-center text-lg shrink-0">
        {icon}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between mb-0.5">
          <p className="text-xs font-semibold text-white/80 truncate">{rankLabel}</p>
          <p className="text-[10px] font-mono text-white/30 shrink-0 ml-2">Lv.{data.level}</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
            <motion.div initial={{ width: 0 }} animate={{ width: `${pct}%` }} className="h-full rounded-full bg-white/50" />
          </div>
          <span className="text-[8px] text-white/30 font-mono shrink-0">{data.xp}/{data.xpToNext} XP</span>
        </div>
      </div>
    </div>
  )
}

export function StreakDisplay({ data, loading }: {
  data: { current: number; best: number; todayDone: boolean; nextMilestone: number } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-12 w-28" />
  if (!data) return null
  const daysLeft = data.nextMilestone - data.current
  return (
    <div className="flex items-center gap-3 p-3 rounded-xl bg-white/[0.03] border border-white/10">
      <div className="flex items-center gap-1.5">
        <span className={`text-xl ${data.current > 0 ? '' : 'opacity-30'}`}>{'\u{1F525}'}</span>
        <span className={`text-lg font-bold font-mono ${data.current > 0 ? 'text-white' : 'text-white/30'}`}>
          {data.current}
        </span>
        <span className="text-[9px] text-white/30">days</span>
      </div>
      <div className="w-px h-8 bg-white/10" />
      <div className="text-[9px] text-white/30 leading-tight">
        <p>Best: {data.best}d</p>
        {!data.todayDone && data.current > 0 && (
          <p className="text-amber-400/60 mt-0.5">Upload today!</p>
        )}
        {data.current > 0 && daysLeft > 0 && (
          <p className="text-white/20">{daysLeft}d to {data.nextMilestone}</p>
        )}
      </div>
    </div>
  )
}

export function GrowthCoach({ insights, loading, onRefresh }: {
  insights: { id: string; icon: string; title: string; description: string; type: string; priority: string }[]
  loading: boolean
  onRefresh: () => void
}) {
  const [open, setOpen] = useState(false)
  if (loading) return <Skeleton className="h-24 w-full" />
  if (insights.length === 0) return null
  const top = insights.filter(i => i.priority === 'high').slice(0, 1)
  const rest = insights.filter(i => i.priority !== 'high')
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <h4 className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">{'\u{1F9E0}'} Growth Coach</h4>
        <button onClick={onRefresh} className="text-[9px] text-white/20 hover:text-white/50 transition-colors">Refresh</button>
      </div>
      {top.map(t => (
        <div key={t.id} className="p-3 rounded-xl bg-white/[0.04] border border-amber-500/20 space-y-1.5">
          <div className="flex items-center gap-1.5">
            <span className="text-sm">{t.icon}</span>
            <p className="text-xs text-amber-400/80 font-semibold">{t.title}</p>
          </div>
          <p className="text-[10px] text-white/50 leading-relaxed">{t.description}</p>
        </div>
      ))}
      {rest.length > 0 && (
        <div className="relative">
          <button onClick={() => setOpen(!open)} className="flex items-center gap-1 text-[9px] text-white/20 hover:text-white/50 transition-colors">
            <span>{open ? 'Less' : `${rest.length} more insights`}</span>
            <svg className={`w-2.5 h-2.5 transition-transform ${open ? 'rotate-180' : ''}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="6 9 12 15 18 9" /></svg>
          </button>
          <AnimatePresence>
            {open && (
              <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="space-y-1.5 mt-1.5 overflow-hidden">
                {rest.map(r => (
                  <div key={r.id} className="p-2 rounded-lg bg-white/[0.02] border border-white/5">
                    <div className="flex items-center gap-1.5 mb-0.5">
                      <span className="text-xs">{r.icon}</span>
                      <p className="text-[10px] text-white/60 font-medium">{r.title}</p>
                    </div>
                    <p className="text-[9px] text-white/30 ml-4">{r.description}</p>
                  </div>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      )}
    </div>
  )
}

export function GoalTracker({ goals, loading }: {
  goals: { id: string; title: string; target: number; current: number; unit: string; aiAdvice: string }[]
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-20 w-full" />
  if (goals.length === 0) return null
  return (
    <div className="space-y-3">
      <h4 className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">{'\u{1F3AF}'} Goal Tracker</h4>
      {goals.map(g => {
        const pct = Math.min((g.current / g.target) * 100, 100)
        return (
          <div key={g.id} className="p-3 rounded-xl bg-white/[0.03] border border-white/10 space-y-1.5">
            <div className="flex items-center justify-between">
              <p className="text-xs text-white/70 font-semibold">{g.title}</p>
              <span className="text-[10px] font-mono text-white/30">{g.current.toLocaleString()}/{g.target.toLocaleString()} {g.unit}</span>
            </div>
            <div className="h-2 rounded-full bg-white/[0.06] overflow-hidden">
              <motion.div initial={{ width: 0 }} animate={{ width: `${pct}%` }} className="h-full rounded-full bg-gradient-to-r from-white/30 to-white/60" />
            </div>
            {g.aiAdvice && (
              <div className="flex items-start gap-1.5 pt-1">
                <span className="text-[9px] text-amber-400/60 mt-0.5">{'\u{1F9E0}'}</span>
                <p className="text-[9px] text-white/30 leading-relaxed">{g.aiAdvice}</p>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

export function AchievementGrid({ achievements, loading }: {
  achievements: { id: string; title: string; description: string; icon: string; unlocked: boolean; unlockedAt?: string }[]
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-24 w-full" />
  if (achievements.length === 0) return null
  const unlocked = achievements.filter(a => a.unlocked)
  const locked = achievements.filter(a => !a.unlocked)
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h4 className="text-xs text-white/30 uppercase tracking-wider font-semibold">{'\u{1F3C6}'} Achievements</h4>
        <span className="text-[10px] text-white/20">{unlocked.length}/{achievements.length}</span>
      </div>
      <div className="grid grid-cols-5 gap-2">
        {unlocked.map(a => (
          <div key={a.id} className="group relative flex flex-col items-center gap-1 p-2 rounded-xl bg-white/[0.04] border border-white/10 hover:border-white/20 transition-all cursor-default">
            <span className="text-xl">{a.icon}</span>
            <p className="text-[7px] text-white/50 text-center leading-tight">{a.title}</p>
            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-36 p-2 rounded-lg bg-black/90 border border-white/10 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
              <p className="text-[9px] text-white/80 font-semibold">{a.title}</p>
              <p className="text-[8px] text-white/40 mt-0.5">{a.description}</p>
            </div>
          </div>
        ))}
        {locked.map(a => (
          <div key={a.id} className="flex flex-col items-center gap-1 p-2 rounded-xl bg-white/[0.02] border border-white/5 opacity-40">
            <span className="text-xl grayscale">{a.icon}</span>
            <p className="text-[7px] text-white/30 text-center leading-tight">{a.title}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

export function CommentReplyAI({ comment, suggestions, loading, onSelect, onGenerate }: {
  comment: string
  suggestions: { id: string; text: string; tone: string; confidence: number }[]
  loading: boolean
  onSelect: (text: string) => void
  onGenerate: (tone?: string) => void
}) {
  const [selectedTone, setSelectedTone] = useState('casual')
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <p className="text-[10px] text-white/30 uppercase tracking-wider font-semibold">{'\u{1F4AC}'} AI Reply</p>
        <div className="flex gap-1">
          {['casual', 'professional', 'excited'].map(tone => (
            <button
              key={tone}
              onClick={() => { setSelectedTone(tone); onGenerate(tone) }}
              className={`px-2 py-0.5 rounded text-[8px] capitalize transition-all ${
                selectedTone === tone ? 'bg-white/[0.08] text-white/70 border border-white/20' : 'text-white/30 hover:text-white/50'
              }`}
            >
              {tone}
            </button>
          ))}
        </div>
      </div>
      <div className="p-2 rounded-lg bg-white/[0.03] border border-white/10 text-[10px] text-white/50 italic">
        &ldquo;{comment}&rdquo;
      </div>
      {loading ? (
        <div className="space-y-1.5">
          <Skeleton className="h-8 w-full" />
          <Skeleton className="h-8 w-3/4" />
        </div>
      ) : suggestions.length > 0 ? (
        <div className="space-y-1">
          {suggestions.map(s => (
            <button
              key={s.id}
              onClick={() => onSelect(s.text)}
              className="w-full text-left p-2 rounded-lg bg-white/[0.03] border border-white/10 hover:bg-white/[0.06] hover:border-white/20 transition-all"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px] text-white/60 flex-1">{s.text}</span>
                <span className="text-[8px] text-white/20 shrink-0">{Math.round(s.confidence * 100)}%</span>
              </div>
              <p className="text-[8px] text-white/20 capitalize">{s.tone}</p>
            </button>
          ))}
        </div>
      ) : (
        <p className="text-[9px] text-white/20">Enter a comment and generate replies</p>
      )}
    </div>
  )
}

export function CreatorHeatmap({ data, loading }: {
  data: { entries: { day: string; hour: number; count: number }[]; bestDay: string; bestHour: number; bestType: string } | null
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-32 w-full" />
  if (!data) return null
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
  const hours = Array.from({ length: 24 }, (_, i) => i)
  const map = new Map<string, number>()
  data.entries.forEach(e => map.set(`${e.day}-${e.hour}`, e.count))
  const maxCount = Math.max(...data.entries.map(e => e.count), 1)
  return (
    <div className="space-y-2">
      <h4 className="text-xs text-white/30 uppercase tracking-wider font-semibold">{'\u{1F321}\uFE0F'} Activity Heatmap</h4>
      <div className="overflow-x-auto">
        <div className="flex gap-0.5 min-w-[480px]">
          <div className="w-6 shrink-0" />
          {hours.filter(h => h % 3 === 0).map(h => (
            <div key={h} className="flex-1 text-[7px] text-white/20 text-center">{h}</div>
          ))}
        </div>
        {days.map(day => (
          <div key={day} className="flex gap-0.5 items-center mt-0.5">
            <div className="w-6 shrink-0 text-[7px] text-white/30">{day}</div>
            {hours.map(hour => {
              const count = map.get(`${day}-${hour}`) || 0
              const intensity = count > 0 ? 0.15 + (count / maxCount) * 0.85 : 0
              return (
                <div
                  key={`${day}-${hour}`}
                  className="flex-1 aspect-square rounded-sm transition-all"
                  style={{ backgroundColor: `rgba(255,255,255,${intensity})` }}
                  title={`${day} ${hour}:00 - ${count} activities`}
                />
              )
            })}
          </div>
        ))}
      </div>
      <div className="flex items-center justify-between text-[8px] text-white/20">
        <p>Best day: <span className="text-white/50 capitalize">{data.bestDay}</span></p>
        <p>Best time: <span className="text-white/50">{data.bestHour}:00</span></p>
        <p>Top type: <span className="text-white/50 capitalize">{data.bestType}</span></p>
      </div>
    </div>
  )
}

export function RetentionBanner({ data, loading, onDismiss }: {
  data: { inactiveDays: number; isWarning: boolean; audienceDrop: boolean; message: string } | null
  loading: boolean
  onDismiss: () => void
}) {
  const [dismissed, setDismissed] = useState(false)
  if (loading || !data || dismissed || !data.isWarning) return null
  return (
    <motion.div
      initial={{ opacity: 0, height: 0 }}
      animate={{ opacity: 1, height: 'auto' }}
      exit={{ opacity: 0, height: 0 }}
      className="p-4 rounded-xl bg-gradient-to-r from-amber-500/[0.08] to-red-500/[0.08] border border-amber-500/20 mb-6 overflow-hidden"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="w-8 h-8 rounded-lg bg-amber-500/10 flex items-center justify-center text-sm shrink-0">{'\u{23F0}'}</div>
          <div>
            <p className="text-sm font-semibold text-amber-400/80">{data.inactiveDays > 0 ? `${data.inactiveDays} days inactive` : 'Audience dropping'}</p>
            <p className="text-xs text-white/50 mt-1 leading-relaxed">{data.message}</p>
          </div>
        </div>
        <button onClick={() => { setDismissed(true); onDismiss() }} className="text-white/20 hover:text-white/50 transition-colors shrink-0">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" /></svg>
        </button>
      </div>
    </motion.div>
  )
}
