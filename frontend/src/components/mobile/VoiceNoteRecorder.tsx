'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { motion } from 'framer-motion'

interface VoiceNoteRecorderProps {
  onSend: (blob: Blob) => void
  onCancel: () => void
}

export default function VoiceNoteRecorder({ onSend, onCancel }: VoiceNoteRecorderProps) {
  const [recording, setRecording] = useState(false)
  const [duration, setDuration] = useState(0)
  const [volume, setVolume] = useState(0)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const timerRef = useRef<ReturnType<typeof setInterval>>()
  const analyserRef = useRef<AnalyserNode>()

  useEffect(() => {
    let stream: MediaStream
    const start = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true })
        const mediaRecorder = new MediaRecorder(stream)
        mediaRecorderRef.current = mediaRecorder
        chunksRef.current = []

        const ctx = new AudioContext()
        const source = ctx.createMediaStreamSource(stream)
        const analyser = ctx.createAnalyser()
        analyser.fftSize = 256
        source.connect(analyser)
        analyserRef.current = analyser

        mediaRecorder.ondataavailable = (e) => {
          if (e.data.size > 0) chunksRef.current.push(e.data)
        }

        mediaRecorder.onstop = () => {
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
          onSend(blob)
          stream.getTracks().forEach(t => t.stop())
        }

        mediaRecorder.start()
        setRecording(true)

        let sec = 0
        timerRef.current = setInterval(() => {
          sec++
          setDuration(sec)
          const data = new Uint8Array(analyser.frequencyBinCount)
          analyser.getByteFrequencyData(data)
          const avg = data.reduce((a, b) => a + b, 0) / data.length
          setVolume(avg / 255)
          if (sec >= 60) stop()
        }, 1000)

      } catch {
        onCancel()
      }
    }

    start()
    return () => {
      clearInterval(timerRef.current)
      stream?.getTracks().forEach(t => t.stop())
    }
  }, [])

  const stop = useCallback(() => {
    clearInterval(timerRef.current)
    mediaRecorderRef.current?.stop()
    setRecording(false)
  }, [])

  const cancel = useCallback(() => {
    clearInterval(timerRef.current)
    mediaRecorderRef.current?.stream.getTracks().forEach(t => t.stop())
    onCancel()
  }, [onCancel])

  const formatTime = (s: number) => {
    const m = Math.floor(s / 60)
    const sec = s % 60
    return `${m}:${sec.toString().padStart(2, '0')}`
  }

  return (
    <div className="flex items-center gap-3 px-3 py-2 rounded-xl" style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}>
      <motion.button
        whileTap={{ scale: 0.9 }}
        onClick={cancel}
        className="w-8 h-8 rounded-full flex items-center justify-center"
        style={{ color: '#ef4444', backgroundColor: 'rgba(239,68,68,0.1)' }}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </motion.button>

      <div className="flex-1 flex items-center gap-2">
        <motion.div
          animate={{ scale: recording ? [1, 1.2, 1] : 1 }}
          transition={{ repeat: Infinity, duration: 0.8 }}
          className="w-2 h-2 rounded-full"
          style={{ backgroundColor: '#ef4444' }}
        />
        <span className="text-sm font-mono" style={{ color: '#EAEAEA' }}>{formatTime(duration)}</span>
        <div className="flex-1 h-1 rounded-full overflow-hidden" style={{ backgroundColor: 'rgba(255,255,255,0.06)' }}>
          <motion.div
            className="h-full rounded-full"
            style={{ backgroundColor: '#EAEAEA' }}
            animate={{ width: `${volume * 100}%` }}
            transition={{ duration: 0.1 }}
          />
        </div>
      </div>

      <motion.button
        whileTap={{ scale: 0.9 }}
        onClick={stop}
        className="w-8 h-8 rounded-full flex items-center justify-center"
        style={{ color: '#EAEAEA', backgroundColor: 'rgba(255,255,255,0.1)' }}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="1" /></svg>
      </motion.button>
    </div>
  )
}
