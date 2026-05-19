'use client'

import { useEffect, useRef, useState, type ReactNode } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X } from 'lucide-react'

interface Props {
  open: boolean
  onClose: () => void
  title?: string
  children: ReactNode
  height?: string
}

export default function BottomSheet({ open, onClose, title, children, height = '70vh' }: Props) {
  const sheetRef = useRef<HTMLDivElement>(null)
  const [startY, setStartY] = useState(0)
  const [translateY, setTranslateY] = useState(0)

  useEffect(() => {
    if (open) document.body.style.overflow = 'hidden'
    else document.body.style.overflow = ''
    return () => { document.body.style.overflow = '' }
  }, [open])

  const handleTouchStart = (e: React.TouchEvent) => {
    setStartY(e.touches[0].clientY)
  }

  const handleTouchMove = (e: React.TouchEvent) => {
    const diff = e.touches[0].clientY - startY
    if (diff > 0) setTranslateY(diff)
  }

  const handleTouchEnd = () => {
    if (translateY > 100) onClose()
    setTranslateY(0)
  }

  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
            onClick={onClose}
          />
          <motion.div
            ref={sheetRef}
            initial={{ y: '100%' }}
            animate={{ y: 0 }}
            exit={{ y: '100%' }}
            transition={{ type: 'spring', damping: 30, stiffness: 300 }}
            style={{ height, transform: `translateY(${translateY}px)` }}
            className="fixed bottom-0 left-0 right-0 z-50 bg-[#111] rounded-t-2xl border-t border-white/[0.08]"
          >
            <div
              onTouchStart={handleTouchStart}
              onTouchMove={handleTouchMove}
              onTouchEnd={handleTouchEnd}
              className="w-full pt-2 pb-1 flex justify-center cursor-grab active:cursor-grabbing"
            >
              <div className="w-10 h-1 rounded-full bg-white/20" />
            </div>

            {title && (
              <div className="flex items-center justify-between px-5 py-3 border-b border-white/[0.06]">
                <h3 className="text-sm font-semibold text-[#EAEAEA]">{title}</h3>
                <button onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/5 transition-colors">
                  <X className="w-4 h-4 text-[#8F8F8F]" />
                </button>
              </div>
            )}

            <div className="overflow-y-auto h-full pb-8 px-5">
              {children}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}
