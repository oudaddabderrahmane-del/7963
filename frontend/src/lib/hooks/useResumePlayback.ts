'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { getPlaybackResume, reportPlaybackProgress } from '@/lib/api/streaming'

const LOCAL_RESUME_KEY = 'resume_'
const SAVE_INTERVAL = 15000

export function useResumePlayback(videoId: string) {
  const [resumeSeconds, setResumeSeconds] = useState(0)
  const [showResume, setShowResume] = useState(false)
  const lastSavedRef = useRef(0)
  const videoIdRef = useRef(videoId)

  useEffect(() => {
    videoIdRef.current = videoId
  }, [videoId])

  useEffect(() => {
    if (!videoId) return

    const stored = localStorage.getItem(`${LOCAL_RESUME_KEY}${videoId}`)
    if (stored) {
      const parsed = JSON.parse(stored)
      const seconds = parsed.seconds || 0
      if (seconds > 5) {
        setResumeSeconds(seconds)
        setShowResume(true)
      }
    }

    getPlaybackResume(videoId).then((data) => {
      if (data && data.seconds > 5) {
        setResumeSeconds(data.seconds)
        setShowResume(true)
      }
    }).catch(() => {})

    const interval = setInterval(() => {
      const current = lastSavedRef.current
      if (current > 0) {
        localStorage.setItem(
          `${LOCAL_RESUME_KEY}${videoIdRef.current}`,
          JSON.stringify({ seconds: current, updated_at: new Date().toISOString() })
        )
        reportPlaybackProgress(videoIdRef.current, current).catch(() => {})
      }
    }, SAVE_INTERVAL)

    return () => clearInterval(interval)
  }, [videoId])

  const saveProgress = useCallback((seconds: number) => {
    lastSavedRef.current = seconds
  }, [])

  const dismissResume = useCallback(() => {
    setShowResume(false)
  }, [])

  const clearResume = useCallback(() => {
    localStorage.removeItem(`${LOCAL_RESUME_KEY}${videoId}`)
    setShowResume(false)
    setResumeSeconds(0)
  }, [videoId])

  return {
    resumeSeconds,
    showResume,
    saveProgress,
    dismissResume,
    clearResume,
  }
}

export function useSmartPreload(videoIds: string[]) {
  useEffect(() => {
    if (typeof window === 'undefined') return

    const preloadNext = videoIds[0]
    if (!preloadNext) return

    const timer = setTimeout(() => {
      const link = document.createElement('link')
      link.rel = 'preload'
      link.as = 'fetch'
      link.href = `/api/v1/stream/${preloadNext}/manifest?format=hls`
      link.crossOrigin = 'anonymous'
      document.head.appendChild(link)

      const videoLink = document.createElement('link')
      videoLink.rel = 'preload'
      videoLink.as = 'video'
      videoLink.href = `/api/v1/stream/${preloadNext}/segment/0`
      document.head.appendChild(videoLink)
    }, 2000)

    return () => clearTimeout(timer)
  }, [videoIds])
}

export function estimateBandwidth(): Promise<number> {
  return new Promise((resolve) => {
    const nav = navigator as any
    if (!nav.connection) {
      resolve(5000)
      return
    }
    const conn = nav.connection
    const rtt = conn.rtt || 100
    const downlink = conn.downlink || 5
    resolve(downlink * 1000)
  })
}

const QUALITY_LADDER = [
  { label: '1080p', width: 1920, height: 1080, bitrate: 5000 },
  { label: '720p', width: 1280, height: 720, bitrate: 2500 },
  { label: '480p', width: 854, height: 480, bitrate: 1000 },
  { label: '360p', width: 640, height: 360, bitrate: 500 },
]

export function getOptimalQuality(bandwidthKbps: number): { label: string; bitrate: number } {
  for (const q of QUALITY_LADDER) {
    if (bandwidthKbps >= q.bitrate * 1.5) return q
  }
  return QUALITY_LADDER[QUALITY_LADDER.length - 1]
}

export function getQualityLadder() {
  return QUALITY_LADDER
}
