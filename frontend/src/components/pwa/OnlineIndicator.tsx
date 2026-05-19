'use client'

import { motion, AnimatePresence } from 'framer-motion'
import { usePWA } from '@/lib/hooks/usePWA'

export default function OnlineIndicator() {
  const { isOnline } = usePWA()

  return (
    <AnimatePresence>
      {!isOnline && (
        <motion.div
          initial={{ y: -40, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: -40, opacity: 0 }}
          transition={{ duration: 0.2 }}
          className="fixed top-0 left-0 right-0 z-[9998] bg-[#111111] border-b border-white/10 py-2 px-4 text-center"
        >
          <p className="text-xs text-[#8F8F8F]">
            You're offline — changes will sync when reconnected
          </p>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
