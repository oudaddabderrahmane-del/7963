'use client'

import { useState, useRef, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, FileVideo, Check, X, Clock, AlertTriangle, PauseCircle, PlayCircle } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'

interface UploadFile {
  id: string
  file: File
  progress: number
  status: 'queued' | 'uploading' | 'paused' | 'completed' | 'failed'
  sessionId?: string
  error?: string
}

const CHUNK_SIZE = 5 * 1024 * 1024
const ALLOWED_TYPES = ['video/mp4', 'video/quicktime', 'video/x-matroska', 'video/webm']
const MAX_SIZE = 20 * 1024 * 1024 * 1024

export default function UploadPage() {
  const { user } = useAuth()
  const [files, setFiles] = useState<UploadFile[]>([])
  const [dragging, setDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const getAuthToken = async (): Promise<string | null> => {
    if (!user) return null
    try {
      return await user.getIdToken()
    } catch {
      return null
    }
  }

  const validateFile = (file: File): string | null => {
    if (!ALLOWED_TYPES.includes(file.type) && !file.name.match(/\.(mp4|mov|mkv|webm)$/i)) {
      return 'Unsupported format. Use MP4, MOV, MKV, or WebM.'
    }
    if (file.size > MAX_SIZE) return 'File exceeds 20GB limit.'
    return null
  }

  const addFiles = (newFiles: FileList | File[]) => {
    const toAdd: UploadFile[] = []
    Array.from(newFiles).forEach(file => {
      const error = validateFile(file)
      toAdd.push({
        id: crypto.randomUUID(),
        file,
        progress: 0,
        status: error ? 'failed' : 'queued',
        error: error || undefined,
      })
    })
    setFiles(prev => [...prev, ...toAdd])
  }

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    if (e.dataTransfer.files.length > 0) addFiles(e.dataTransfer.files)
  }, [])

  const removeFile = (id: string) => setFiles(prev => prev.filter(f => f.id !== id))

  const startUpload = async () => {
    const token = await getAuthToken()
    if (!token) {
      alert('You must be signed in to upload. Please sign in and try again.')
      return
    }

    setUploading(true)
    const queued = files.filter(f => f.status === 'queued')

    for (const fileItem of queued) {
      setFiles(prev => prev.map(f => f.id === fileItem.id ? { ...f, status: 'uploading' } : f))

      try {
        const totalChunks = Math.ceil(fileItem.file.size / CHUNK_SIZE)
        const apiBase = process.env.NEXT_PUBLIC_MEDIA_API_URL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8007'

        const startRes = await fetch(`${apiBase}/api/v1/media/upload/start`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
          body: JSON.stringify({
            file_name: fileItem.file.name,
            file_size: fileItem.file.size,
            mime_type: fileItem.file.type || 'video/mp4',
            media_type: 'video',
            total_chunks: totalChunks,
          }),
        })
        if (!startRes.ok) throw new Error(`Failed to start upload (${startRes.status})`)
        const startData = await startRes.json()

        setFiles(prev => prev.map(f => f.id === fileItem.id ? { ...f, sessionId: startData.session_id } : f))

        for (let i = 0; i < totalChunks; i++) {
          setFiles(prev => {
            const current = prev.find(f => f.id === fileItem.id)
            if (current?.status === 'paused') return prev
            return prev
          })

          while (files.find(f => f.id === fileItem.id)?.status === 'paused') {
            await new Promise(r => setTimeout(r, 500))
          }
          if (files.find(f => f.id === fileItem.id)?.status === 'failed') break

          const start = i * CHUNK_SIZE
          const end = Math.min(start + CHUNK_SIZE, fileItem.file.size)
          const chunk = fileItem.file.slice(start, end)

          const formData = new FormData()
          formData.append('chunk', chunk)

          const chunkRes = await fetch(
            `${apiBase}/api/v1/media/upload/chunk?session_id=${startData.session_id}&chunk_index=${i}`,
            {
              method: 'POST',
              headers: { 'Authorization': `Bearer ${token}` },
              body: formData,
            }
          )
          if (!chunkRes.ok) {
            const errBody = await chunkRes.text().catch(() => '')
            throw new Error(`Chunk ${i} failed (${chunkRes.status}): ${errBody}`)
          }

          const progress = ((i + 1) / totalChunks) * 100
          setFiles(prev => prev.map(f => f.id === fileItem.id ? { ...f, progress: Math.round(progress) } : f))
        }

        const completeRes = await fetch(`${apiBase}/api/v1/media/upload/complete`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
          body: JSON.stringify({ session_id: startData.session_id, title: fileItem.file.name }),
        })
        if (!completeRes.ok) throw new Error(`Failed to complete upload (${completeRes.status})`)

        setFiles(prev => prev.map(f => f.id === fileItem.id ? { ...f, status: 'completed', progress: 100 } : f))
      } catch (err: any) {
        setFiles(prev => prev.map(f => f.id === fileItem.id ? { ...f, status: 'failed', error: err.message } : f))
      }
    }

    setUploading(false)
  }

  const togglePause = (id: string) => {
    setFiles(prev => prev.map(f =>
      f.id === id ? { ...f, status: f.status === 'paused' ? 'uploading' : 'paused' } : f
    ))
  }

  const queuedCount = files.filter(f => f.status === 'queued').length
  const hasCompleted = files.some(f => f.status === 'completed')

  if (!user) {
    return (
      <div className="min-h-screen bg-[#090909] flex items-center justify-center">
        <p className="text-[#8F8F8F]">Sign in to upload</p>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-[#EAEAEA]">Upload</h1>
          <p className="text-sm text-[#8F8F8F] mt-1">Upload videos to 7963 — MP4, MOV, MKV, WebM up to 20GB</p>
        </div>

        <div
          onDragOver={e => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          className={`border-2 border-dashed rounded-2xl p-12 text-center transition-all cursor-pointer ${
            dragging ? 'border-white/30 bg-white/[0.02]' : 'border-white/10 hover:border-white/20'
          }`}
          onClick={() => inputRef.current?.click()}
        >
          <Upload className="w-12 h-12 text-[#6F6F6F] mx-auto mb-4" />
          <p className="text-[#EAEAEA] font-medium">Drop videos here or click to browse</p>
          <p className="text-xs text-[#6F6F6F] mt-2">MP4, MOV, MKV, WebM — up to 20GB</p>
          <input ref={inputRef} type="file" multiple accept=".mp4,.mov,.mkv,.webm,video/*" onChange={e => { if (e.target.files?.length) addFiles(e.target.files) }} className="hidden" />
        </div>

        {files.length > 0 && (
          <div className="mt-8 space-y-3">
            <div className="flex items-center justify-between">
              <p className="text-sm text-[#8F8F8F]">{files.length} file{files.length > 1 ? 's' : ''}</p>
              {queuedCount > 0 && !uploading && (
                <button onClick={startUpload} className="px-5 py-2 rounded-xl bg-white/10 text-[#EAEAEA] text-sm font-medium hover:bg-white/15 transition-colors">
                  Upload {queuedCount} file{queuedCount > 1 ? 's' : ''}
                </button>
              )}
            </div>

            {files.map((fileItem, i) => (
              <motion.div
                key={fileItem.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="flex items-center gap-4 p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
              >
                <div className="w-10 h-10 rounded-xl bg-white/5 flex items-center justify-center flex-shrink-0">
                  <FileVideo className="w-5 h-5 text-[#6F6F6F]" />
                </div>

                <div className="flex-1 min-w-0">
                  <p className="text-sm text-[#EAEAEA] font-medium truncate">{fileItem.file.name}</p>
                  <p className="text-xs text-[#6F6F6F] mt-0.5">
                    {(fileItem.file.size / (1024 * 1024)).toFixed(1)} MB
                    {fileItem.status === 'uploading' && ` · ${fileItem.progress}%`}
                  </p>

                  {fileItem.status === 'uploading' && (
                    <div className="mt-2 h-1 rounded-full bg-white/5 overflow-hidden">
                      <motion.div
                        className="h-full bg-white/30 rounded-full"
                        initial={{ width: 0 }}
                        animate={{ width: `${fileItem.progress}%` }}
                        transition={{ duration: 0.3 }}
                      />
                    </div>
                  )}

                  {fileItem.error && (
                    <p className="text-xs text-red-400 mt-1">{fileItem.error}</p>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  {fileItem.status === 'queued' && <Clock className="w-4 h-4 text-[#6F6F6F]" />}
                  {fileItem.status === 'uploading' && (
                    <button onClick={() => togglePause(fileItem.id)} className="p-1.5 rounded-lg hover:bg-white/5 transition-colors">
                      <PauseCircle className="w-4 h-4 text-[#8F8F8F]" />
                    </button>
                  )}
                  {fileItem.status === 'paused' && (
                    <button onClick={() => togglePause(fileItem.id)} className="p-1.5 rounded-lg hover:bg-white/5 transition-colors">
                      <PlayCircle className="w-4 h-4 text-yellow-400" />
                    </button>
                  )}
                  {fileItem.status === 'completed' && <Check className="w-4 h-4 text-green-400" />}
                  {fileItem.status === 'failed' && <AlertTriangle className="w-4 h-4 text-red-400" />}
                  {fileItem.status !== 'uploading' && (
                    <button onClick={() => removeFile(fileItem.id)} className="p-1.5 rounded-lg hover:bg-white/5 transition-colors">
                      <X className="w-4 h-4 text-[#6F6F6F]" />
                    </button>
                  )}
                </div>
              </motion.div>
            ))}
          </div>
        )}

        {hasCompleted && (
          <div className="mt-8 p-4 rounded-xl bg-green-500/5 border border-green-500/10 text-center">
            <Check className="w-6 h-6 text-green-400 mx-auto mb-2" />
            <p className="text-sm text-green-300">Upload complete! Videos are being processed.</p>
          </div>
        )}
      </div>
    </div>
  )
}
