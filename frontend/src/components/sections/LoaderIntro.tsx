'use client'

import { useEffect, useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Loader2 } from 'lucide-react'

interface LoaderIntroProps {
  onComplete: () => void
}

export default function LoaderIntro({ onComplete }: LoaderIntroProps) {
  const [progress, setProgress] = useState(0)
  const [statusText, setStatusText] = useState('INITIALIZING SYSTEM')
  const [show, setShow] = useState(true)

  const statuses = [
    { at: 0, text: 'INITIALIZING SYSTEM' },
    { at: 15, text: 'WAKING UP AI CORE' },
    { at: 30, text: 'CONNECTING TO DATABASE' },
    { at: 45, text: 'LOADING NEURAL NETWORKS' },
    { at: 60, text: 'SYNCHRONIZING CACHE' },
    { at: 75, text: 'CALIBRATING SENSORS' },
    { at: 85, text: 'ESTABLISHING SECURE CONNECTION' },
    { at: 95, text: 'SYSTEM READY' },
  ]

  useEffect(() => {
    const duration = 2500
    const interval = 30
    const step = 100 / (duration / interval)

    const timer = setInterval(() => {
      setProgress((prev) => {
        const next = Math.min(prev + step, 100)
        const status = statuses
          .slice()
          .reverse()
          .find((s) => next >= s.at)
        if (status) setStatusText(status.text)

        if (next >= 100) {
          clearInterval(timer)
          setTimeout(() => {
            setShow(false)
            setTimeout(onComplete, 500)
          }, 400)
        }
        return next
      })
    }, interval)

    return () => clearInterval(timer)
  }, [onComplete])

  return (
    <AnimatePresence>
      {show && (
        <motion.div
          initial={{ opacity: 1 }}
          exit={{
            opacity: 0,
            transition: { duration: 0.6, ease: 'easeInOut' },
          }}
          className="fixed inset-0 z-[100] flex flex-col items-center justify-center bg-black"
        >
          <div className="relative flex flex-col items-center gap-12">
            <motion.div
              animate={{
                rotate: 360,
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: 'linear',
              }}
              className="relative"
            >
              <div className="w-20 h-20 rounded-full border-2 border-cyan-500/20 flex items-center justify-center">
                <div className="w-14 h-14 rounded-full border border-cyan-400/30 flex items-center justify-center">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 animate-pulse" />
                </div>
              </div>

              {[1, 2, 3].map((ring) => (
                <motion.div
                  key={ring}
                  className="absolute inset-0 rounded-full border border-cyan-500/10"
                  animate={{
                    scale: [1, 1 + ring * 0.3],
                    opacity: [0.3, 0],
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    delay: ring * 0.3,
                    ease: 'easeOut',
                  }}
                />
              ))}
            </motion.div>

            <div className="flex flex-col items-center gap-6">
              <motion.p
                className="text-xs font-mono tracking-[0.3em] text-cyan-400"
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 2, repeat: Infinity }}
              >
                {statusText}
              </motion.p>

              <div className="w-48 h-[1px] bg-white/5 relative overflow-hidden">
                <motion.div
                  className="absolute inset-y-0 left-0 bg-gradient-to-r from-cyan-400 via-blue-500 to-cyan-400"
                  style={{ width: `${progress}%` }}
                  transition={{ duration: 0.1 }}
                />
              </div>

              <p className="text-xs font-mono text-gray-600">
                {Math.round(progress)}%
              </p>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
