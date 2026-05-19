'use client'

import { useRef, useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Play, Pause, Volume2, VolumeX, Maximize, Minimize,
  Radio, Users, Heart, MessageSquare, Scissors,
} from 'lucide-react'

let HlsModule: any = null
if (typeof window !== 'undefined') {
  import('hls.js').then(m => { HlsModule = m.default }).catch(() => {})
}

interface Props {
  hlsUrl: string
  title: string
  viewerCount?: number
  likeCount?: number
  onClip?: () => void
}

export default function LivePlayer({ hlsUrl, title, viewerCount = 0, likeCount = 0, onClip }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [playing, setPlaying] = useState(false)
  const [muted, setMuted] = useState(false)
  const [volume, setVolume] = useState(1)
  const [fullscreen, setFullscreen] = useState(false)
  const [showControls, setShowControls] = useState(true)
  const [liked, setLiked] = useState(false)
  const [likeAnim, setLikeAnim] = useState(false)
  const controlsTimer = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    const video = videoRef.current
    if (!video) return

    video.addEventListener('play', () => setPlaying(true))
    video.addEventListener('pause', () => setPlaying(false))

    if (HlsModule && !video.canPlayType('application/vnd.apple.mpegurl')) {
      const hls = new HlsModule()
      hls.loadSource(hlsUrl)
      hls.attachMedia(video)
    } else {
      video.src = hlsUrl
    }

    return () => { video.removeEventListener('play', () => {}); video.removeEventListener('pause', () => {}) }
  }, [hlsUrl])

  const togglePlay = useCallback(() => {
    const video = videoRef.current
    if (!video) return
    playing ? video.pause() : video.play()
  }, [playing])

  const toggleMute = useCallback(() => {
    const video = videoRef.current
    if (!video) return
    video.muted = !muted
    setMuted(!muted)
  }, [muted])

  const handleLike = useCallback(() => {
    setLiked(!liked)
    setLikeAnim(true)
    setTimeout(() => setLikeAnim(false), 500)
  }, [liked])

  const toggleFullscreen = useCallback(() => {
    if (!containerRef.current) return
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen()
      setFullscreen(true)
    } else {
      document.exitFullscreen()
      setFullscreen(false)
    }
  }, [])

  useEffect(() => {
    const show = () => { setShowControls(true); clearTimeout(controlsTimer.current); controlsTimer.current = setTimeout(() => { if (playing) setShowControls(false) }, 3000) }
    const container = containerRef.current
    container?.addEventListener('mousemove', show)
    container?.addEventListener('mouseenter', show)
    return () => { container?.removeEventListener('mousemove', show); container?.removeEventListener('mouseenter', show) }
  }, [playing])

  return (
    <div ref={containerRef} className="relative bg-black rounded-xl overflow-hidden group select-none" style={{ aspectRatio: '16/9' }}>
      <video ref={videoRef} className="w-full h-full object-contain" playsInline muted={muted} />

      {/* Live badge */}
      <div className="absolute top-4 left-4 flex items-center gap-3">
        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-red-500/80 backdrop-blur-sm">
          <span className="w-2 h-2 rounded-full bg-white animate-pulse" />
          <span className="text-[11px] font-semibold text-white uppercase tracking-wider">LIVE</span>
        </div>
        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-black/50 backdrop-blur-sm">
          <Users className="w-3.5 h-3.5 text-white/80" />
          <span className="text-xs text-white/80 font-mono">{viewerCount}</span>
        </div>
      </div>

      <AnimatePresence>
        {!playing && (
          <motion.button
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            onClick={togglePlay}
            className="absolute inset-0 flex items-center justify-center bg-black/30 backdrop-blur-sm"
          >
            <div className="w-14 h-14 rounded-full bg-white/10 backdrop-blur-md flex items-center justify-center border border-white/20">
              <Play className="w-6 h-6 text-white ml-1" />
            </div>
          </motion.button>
        )}
      </AnimatePresence>

      {/* Controls */}
      <AnimatePresence>
        {showControls && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-black/30 flex flex-col justify-end"
          >
            <div className="flex items-center justify-between px-4 pb-4">
              <div className="flex items-center gap-2">
                <button onClick={togglePlay} className="p-2 rounded-lg hover:bg-white/10 transition-colors">
                  {playing ? <Pause className="w-5 h-5 text-white" /> : <Play className="w-5 h-5 text-white" />}
                </button>
                <button onClick={toggleMute} className="p-2 rounded-lg hover:bg-white/10 transition-colors">
                  {muted ? <VolumeX className="w-4 h-4 text-white" /> : <Volume2 className="w-4 h-4 text-white" />}
                </button>
                <span className="text-sm text-white/90 font-medium ml-2 truncate max-w-[200px]">{title}</span>
              </div>

              <div className="flex items-center gap-1">
                <button onClick={handleLike} className="p-2 rounded-lg hover:bg-white/10 transition-colors relative">
                  <Heart className={`w-4 h-4 ${liked ? 'text-red-400 fill-red-400' : 'text-white/80'}`} />
                  <AnimatePresence>{likeAnim && <motion.span initial={{ opacity: 1, y: 0 }} animate={{ opacity: 0, y: -20 }} exit={{ opacity: 0 }} className="absolute -top-2 left-1/2 -translate-x-1/2 text-red-400 text-sm">+1</motion.span>}</AnimatePresence>
                </button>
                {onClip && (
                  <button onClick={onClip} className="p-2 rounded-lg hover:bg-white/10 transition-colors">
                    <Scissors className="w-4 h-4 text-white/80" />
                  </button>
                )}
                <button onClick={toggleFullscreen} className="p-2 rounded-lg hover:bg-white/10 transition-colors">
                  {fullscreen ? <Minimize className="w-4 h-4 text-white" /> : <Maximize className="w-4 h-4 text-white" />}
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
