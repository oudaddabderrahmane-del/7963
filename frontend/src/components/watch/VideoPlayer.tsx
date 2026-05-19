'use client'

import { useRef, useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Play, Pause, Volume2, VolumeX, Maximize, Minimize,
  Settings, Subtitles, SkipBack, SkipForward,
  PictureInPicture2, Monitor, ChevronDown,
} from 'lucide-react'

interface Props {
  src: string
  poster?: string
  title?: string
  autoPlay?: boolean
  onTimeUpdate?: (time: number) => void
  onEnded?: () => void
}

const QUALITIES = ['1080p', '720p', '480p', '360p', 'Auto']
const SPEEDS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2]

export default function VideoPlayer({ src, poster, title, autoPlay, onTimeUpdate, onEnded }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const progressRef = useRef<HTMLDivElement>(null)
  const [playing, setPlaying] = useState(false)
  const [muted, setMuted] = useState(false)
  const [volume, setVolume] = useState(1)
  const [currentTime, setCurrentTime] = useState(0)
  const [duration, setDuration] = useState(0)
  const [buffered, setBuffered] = useState(0)
  const [fullscreen, setFullscreen] = useState(false)
  const [theater, setTheater] = useState(false)
  const [showControls, setShowControls] = useState(true)
  const [showSettings, setShowSettings] = useState(false)
  const [showQuality, setShowQuality] = useState(false)
  const [showSpeed, setShowSpeed] = useState(false)
  const [quality, setQuality] = useState('Auto')
  const [speed, setSpeed] = useState(1)
  const [pip, setPip] = useState(false)
  const controlsTimer = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    const video = videoRef.current
    if (!video) return

    const onPlay = () => setPlaying(true)
    const onPause = () => setPlaying(false)
    const onTime = () => { setCurrentTime(video.currentTime); onTimeUpdate?.(video.currentTime) }
    const onLoaded = () => setDuration(video.duration)
    const onProgress = () => {
      if (video.buffered.length > 0) {
        setBuffered(video.buffered.end(video.buffered.length - 1))
      }
    }
    const onEnd = () => { setPlaying(false); onEnded?.() }
    const onLeavePip = () => setPip(false)

    video.addEventListener('play', onPlay)
    video.addEventListener('pause', onPause)
    video.addEventListener('timeupdate', onTime)
    video.addEventListener('loadedmetadata', onLoaded)
    video.addEventListener('progress', onProgress)
    video.addEventListener('ended', onEnd)
    video.addEventListener('leavepictureinpicture', onLeavePip)

    return () => {
      video.removeEventListener('play', onPlay)
      video.removeEventListener('pause', onPause)
      video.removeEventListener('timeupdate', onTime)
      video.removeEventListener('loadedmetadata', onLoaded)
      video.removeEventListener('progress', onProgress)
      video.removeEventListener('ended', onEnd)
      video.removeEventListener('leavepictureinpicture', onLeavePip)
    }
  }, [onTimeUpdate, onEnded])

  const togglePlay = useCallback(() => {
    const video = videoRef.current
    if (!video) return
    playing ? video.pause() : video.play()
  }, [playing])

  const handleVolume = useCallback((v: number) => {
    const video = videoRef.current
    if (!video) return
    video.volume = v
    setVolume(v)
    setMuted(v === 0)
  }, [])

  const handleSeek = useCallback((e: React.MouseEvent) => {
    const video = videoRef.current
    const progress = progressRef.current
    if (!video || !progress) return
    const rect = progress.getBoundingClientRect()
    const pos = (e.clientX - rect.left) / rect.width
    video.currentTime = pos * duration
  }, [duration])

  const skip = useCallback((sec: number) => {
    const video = videoRef.current
    if (!video) return
    video.currentTime = Math.max(0, Math.min(video.duration, video.currentTime + sec))
  }, [])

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

  const toggleTheater = useCallback(() => setTheater(t => !t), [])

  const togglePip = useCallback(async () => {
    const video = videoRef.current
    if (!video) return
    try {
      if (document.pictureInPictureElement) {
        await document.exitPictureInPicture()
        setPip(false)
      } else {
        await video.requestPictureInPicture()
        setPip(true)
      }
    } catch {}
  }, [])

  const handleSpeed = useCallback((s: number) => {
    const video = videoRef.current
    if (!video) return
    video.playbackRate = s
    setSpeed(s)
    setShowSpeed(false)
    setShowSettings(false)
  }, [])

  const handleKey = useCallback((e: KeyboardEvent) => {
    switch (e.key) {
      case ' ':
      case 'k': e.preventDefault(); togglePlay(); break
      case 'f': toggleFullscreen(); break
      case 't': toggleTheater(); break
      case 'm': handleVolume(muted ? volume : 0); break
      case 'ArrowLeft': skip(-5); break
      case 'ArrowRight': skip(5); break
      case 'i': togglePip(); break
    }
  }, [togglePlay, toggleFullscreen, toggleTheater, handleVolume, muted, volume, skip, togglePip])

  useEffect(() => {
    document.addEventListener('keydown', handleKey)
    return () => document.removeEventListener('keydown', handleKey)
  }, [handleKey])

  useEffect(() => {
    const show = () => { setShowControls(true); clearTimeout(controlsTimer.current); controlsTimer.current = setTimeout(() => { if (playing) setShowControls(false) }, 3000) }
    const container = containerRef.current
    container?.addEventListener('mousemove', show)
    container?.addEventListener('mouseenter', show)
    container?.addEventListener('mouseleave', () => { if (playing) setShowControls(false) })
    return () => { container?.removeEventListener('mousemove', show); container?.removeEventListener('mouseenter', show); container?.removeEventListener('mouseleave', () => {}) }
  }, [playing])

  const formatTime = (s: number) => {
    const h = Math.floor(s / 3600)
    const m = Math.floor((s % 3600) / 60)
    const sec = Math.floor(s % 60)
    if (h > 0) return `${h}:${m.toString().padStart(2, '0')}:${sec.toString().padStart(2, '0')}`
    return `${m}:${sec.toString().padStart(2, '0')}`
  }

  const progress = duration > 0 ? (currentTime / duration) * 100 : 0
  const bufferProgress = duration > 0 ? (buffered / duration) * 100 : 0

  return (
    <div
      ref={containerRef}
      className={`relative bg-black rounded-xl overflow-hidden group select-none ${
        theater ? 'max-w-full' : ''
      }`}
      style={{ aspectRatio: '16/9', maxHeight: theater ? '80vh' : undefined }}
    >
      <video
        ref={videoRef}
        src={src}
        poster={poster}
        className="w-full h-full object-contain cursor-pointer"
        onClick={togglePlay}
        playsInline
        preload="metadata"
      />

      {/* Center play button */}
      <AnimatePresence>
        {!playing && (
          <motion.button
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            onClick={togglePlay}
            className="absolute inset-0 flex items-center justify-center bg-black/20 backdrop-blur-sm"
          >
            <div className="w-16 h-16 rounded-full bg-white/10 backdrop-blur-md flex items-center justify-center border border-white/20">
              <Play className="w-7 h-7 text-white ml-1" />
            </div>
          </motion.button>
        )}
      </AnimatePresence>

      {/* Controls overlay */}
      <AnimatePresence>
        {showControls && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-black/40 flex flex-col justify-end"
          >
            {/* Title */}
            {title && (
              <div className="px-5 pb-2">
                <p className="text-sm font-medium text-white/90">{title}</p>
              </div>
            )}

            {/* Progress bar */}
            <div
              ref={progressRef}
              className="relative h-1.5 mx-4 mb-3 rounded-full bg-white/20 cursor-pointer group/progress"
              onClick={handleSeek}
            >
              <div className="absolute inset-0 rounded-full bg-white/20" />
              <div className="absolute inset-y-0 left-0 rounded-full bg-white/40" style={{ width: `${bufferProgress}%` }} />
              <div className="absolute inset-y-0 left-0 rounded-full bg-white group-hover/progress:bg-blue-400 transition-colors" style={{ width: `${progress}%` }}>
                <div className="absolute right-0 top-1/2 -translate-y-1/2 w-3 h-3 rounded-full bg-white opacity-0 group-hover/progress:opacity-100 transition-opacity" />
              </div>
            </div>

            {/* Controls row */}
            <div className="flex items-center justify-between px-4 pb-3">
              <div className="flex items-center gap-2">
                <button onClick={togglePlay} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors">
                  {playing ? <Pause className="w-5 h-5 text-white" /> : <Play className="w-5 h-5 text-white" />}
                </button>
                <button onClick={() => skip(-10)} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors hidden sm:block">
                  <SkipBack className="w-4 h-4 text-white/80" />
                </button>
                <button onClick={() => skip(10)} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors hidden sm:block">
                  <SkipForward className="w-4 h-4 text-white/80" />
                </button>

                <div className="flex items-center gap-1 ml-2">
                  <button onClick={() => handleVolume(muted ? volume : 0)} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors">
                    {muted || volume === 0 ? <VolumeX className="w-4 h-4 text-white/80" /> : <Volume2 className="w-4 h-4 text-white/80" />}
                  </button>
                  <input
                    type="range"
                    min={0}
                    max={1}
                    step={0.05}
                    value={muted ? 0 : volume}
                    onChange={e => handleVolume(parseFloat(e.target.value))}
                    className="w-20 h-1 accent-white hidden sm:block"
                  />
                </div>

                <span className="text-xs text-white/60 ml-2 font-mono">
                  {formatTime(currentTime)} / {formatTime(duration)}
                </span>
              </div>

              <div className="flex items-center gap-1">
                <button onClick={() => { setShowSettings(!showSettings); setShowQuality(false); setShowSpeed(false) }} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors relative">
                  <Settings className="w-4 h-4 text-white/80" />
                </button>
                <button onClick={togglePip} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors hidden sm:block">
                  <PictureInPicture2 className="w-4 h-4 text-white/80" />
                </button>
                <button onClick={toggleTheater} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors hidden md:block">
                  <Monitor className="w-4 h-4 text-white/80" />
                </button>
                <button onClick={toggleFullscreen} className="p-1.5 rounded-lg hover:bg-white/10 transition-colors">
                  {fullscreen ? <Minimize className="w-4 h-4 text-white" /> : <Maximize className="w-4 h-4 text-white" />}
                </button>
              </div>
            </div>

            {/* Settings dropdown */}
            <AnimatePresence>
              {showSettings && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 10 }}
                  className="absolute bottom-20 right-4 w-48 bg-black/90 backdrop-blur-xl rounded-xl border border-white/10 overflow-hidden"
                >
                  <button onClick={() => { setShowQuality(!showQuality); setShowSpeed(false) }} className="w-full flex items-center justify-between px-4 py-2.5 text-sm text-white/80 hover:bg-white/5 transition-colors">
                    Quality <span className="text-xs text-white/40">{quality}</span>
                  </button>
                  <button onClick={() => { setShowSpeed(!showSpeed); setShowQuality(false) }} className="w-full flex items-center justify-between px-4 py-2.5 text-sm text-white/80 hover:bg-white/5 transition-colors">
                    Speed <span className="text-xs text-white/40">{speed}x</span>
                  </button>
                  {showQuality && QUALITIES.map(q => (
                    <button key={q} onClick={() => { setQuality(q); setShowQuality(false); setShowSettings(false) }} className={`w-full text-left px-4 py-2 text-sm transition-colors ${q === quality ? 'text-white bg-white/10' : 'text-white/60 hover:text-white hover:bg-white/5'}`}>{q}</button>
                  ))}
                  {showSpeed && SPEEDS.map(s => (
                    <button key={s} onClick={() => handleSpeed(s)} className={`w-full text-left px-4 py-2 text-sm transition-colors ${s === speed ? 'text-white bg-white/10' : 'text-white/60 hover:text-white hover:bg-white/5'}`}>{s}x</button>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
