'use client'

import { motion, AnimatePresence } from 'framer-motion'
import { usePWA } from '@/lib/hooks/usePWA'

export default function InstallPrompt() {
  const { canInstall, isInstalled, updateReady, install, applyUpdate } = usePWA()

  const showInstall = canInstall && !isInstalled

  return (
    <AnimatePresence>
      {showInstall && (
        <motion.div
          initial={{ y: 80, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 80, opacity: 0 }}
          transition={{ duration: 0.3, ease: 'easeOut' }}
          className="fixed bottom-20 left-4 right-4 z-50 max-w-sm mx-auto"
        >
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-4 shadow-2xl backdrop-blur-xl">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-xl bg-white/5 flex items-center justify-center shrink-0 mt-0.5">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="1.5">
                  <rect x="4" y="2" width="16" height="20" rx="3" />
                  <line x1="12" y1="16" x2="12" y2="10" />
                  <line x1="9" y1="13" x2="15" y2="13" />
                </svg>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-[#EAEAEA]">Install 7963</p>
                <p className="text-xs text-[#8F8F8F] mt-0.5">Get the full app experience</p>
              </div>
              <div className="flex gap-2 shrink-0">
                <button
                  onClick={install}
                  className="px-4 py-1.5 rounded-full bg-white text-black text-xs font-semibold hover:opacity-80 transition-opacity"
                >
                  Install
                </button>
              </div>
            </div>
          </div>
        </motion.div>
      )}

      {updateReady && (
        <motion.div
          initial={{ y: 80, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 80, opacity: 0 }}
          transition={{ duration: 0.3, ease: 'easeOut' }}
          className="fixed bottom-4 left-4 right-4 z-50 max-w-sm mx-auto"
        >
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-4 shadow-2xl backdrop-blur-xl">
            <div className="flex items-center justify-between">
              <p className="text-sm text-[#EAEAEA]">Update available</p>
              <button
                onClick={applyUpdate}
                className="px-4 py-1.5 rounded-full bg-white text-black text-xs font-semibold hover:opacity-80 transition-opacity"
              >
                Reload
              </button>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
