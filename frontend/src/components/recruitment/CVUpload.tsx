'use client'

import { useState, useRef } from 'react'
import { motion } from 'framer-motion'
import { useJobStore } from '@/stores/jobStore'

interface CVUploadProps {
  onUploaded: (url: string) => void
}

export default function CVUpload({ onUploaded }: CVUploadProps) {
  const { uploadCVFile } = useJobStore()
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = async (file: File) => {
    if (!file) return
    if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
      setError('Only PDF files are accepted')
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      setError('File must be under 10MB')
      return
    }

    setError(null)
    setIsUploading(true)

    const url = await uploadCVFile(file)
    if (url) {
      onUploaded(url)
    } else {
      setError('Upload failed. Try again.')
    }
    setIsUploading(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) handleFile(file)
  }

  return (
    <div>
      <div
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
          isDragging
            ? 'border-white/40 bg-white/5'
            : 'border-white/10 hover:border-white/20 bg-black'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleChange}
          className="hidden"
        />

        {isUploading ? (
          <div className="flex flex-col items-center">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
              className="w-8 h-8 border-2 border-white/20 border-t-white rounded-full mb-2"
            />
            <p className="text-sm text-[#8F8F8F]">Uploading...</p>
          </div>
        ) : (
          <>
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5" className="mx-auto mb-3">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
            <p className="text-sm text-[#8F8F8F]">
              {isDragging ? 'Drop your CV here' : 'Drag & drop your CV or click to browse'}
            </p>
            <p className="text-xs text-[#8F8F8F]/60 mt-1">PDF only, max 10MB</p>
          </>
        )}
      </div>

      {error && (
        <motion.p
          initial={{ opacity: 0, y: -4 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-xs text-[#8F8F8F] mt-2"
        >
          {error}
        </motion.p>
      )}
    </div>
  )
}
