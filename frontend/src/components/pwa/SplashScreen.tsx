'use client'

import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function SplashScreen() {
  const [show, setShow] = useState(true)

  useEffect(() => {
    const dismissed = sessionStorage.getItem('splashDismissed')
    if (dismissed) { setShow(false); return }

    const timer = setTimeout(() => {
      setShow(false)
      sessionStorage.setItem('splashDismissed', 'true')
    }, 1500)

    return () => clearTimeout(timer)
  }, [])

  return (
    <AnimatePresence>
      {show && (
        <motion.div
          initial={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.3, ease: 'easeOut' }}
          className="fixed inset-0 z-[9999] bg-[#090909] flex flex-col items-center justify-center"
        >
          <div className="relative">
            <svg width="72" height="72" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect width="100" height="100" rx="20" fill="rgba(255,255,255,0.04)"/>
              <polygon points="50,12 59,34 83,34 65,52 74,78 50,62 26,78 35,52 17,34 41,34" fill="#EAEAEA" opacity="0.9"/>
            </svg>
            <div className="absolute -bottom-2 left-1/2 -translate-x-1/2 flex gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-white/20 dot-pulse" />
              <span className="w-1.5 h-1.5 rounded-full bg-white/20 dot-pulse" style={{ animationDelay: '0.2s' }} />
              <span className="w-1.5 h-1.5 rounded-full bg-white/20 dot-pulse" style={{ animationDelay: '0.4s' }} />
            </div>
          </div>
          <p className="mt-6 text-sm text-[#8F8F8F] tracking-widest uppercase">7963</p>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
