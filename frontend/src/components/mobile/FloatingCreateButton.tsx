'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'

const CREATE_ACTIONS = [
  { label: 'Video', href: '/create/video', icon: 'M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z' },
  { label: 'Short', href: '/create/short', icon: 'M6 3h12M6 21h12M3 6v12M21 6v12' },
  { label: 'Post', href: '/create/post', icon: 'M12 4v16m8-8H4' },
  { label: 'Live', href: '/create/live', icon: 'M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4M5 5l1.5 1.5M19 5l-1.5 1.5' },
]

interface FloatingCreateButtonProps {
  collapsed?: boolean
}

export default function FloatingCreateButton({ collapsed }: FloatingCreateButtonProps) {
  const [open, setOpen] = useState(false)

  if (!collapsed) return null

  return (
    <div className="fixed z-50" style={{ bottom: 72, right: 16 }}>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="absolute bottom-16 right-0 flex flex-col gap-2"
          >
            {CREATE_ACTIONS.map(action => (
              <Link key={action.label} href={action.href}
                onClick={() => setOpen(false)}
                className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-xs font-medium transition-all whitespace-nowrap"
                style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)', color: '#EAEAEA' }}
                onMouseEnter={e => { e.currentTarget.style.backgroundColor = '#151515' }}
                onMouseLeave={e => { e.currentTarget.style.backgroundColor = '#111111' }}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <path d={action.icon} />
                </svg>
                {action.label}
              </Link>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      <motion.button
        whileTap={{ scale: 0.9 }}
        onClick={() => setOpen(!open)}
        className="w-12 h-12 rounded-full flex items-center justify-center shadow-lg"
        style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
      >
        <motion.svg
          width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
          animate={{ rotate: open ? 45 : 0 }}
          transition={{ duration: 0.2 }}
        >
          <line x1="12" y1="5" x2="12" y2="19" />
          <line x1="5" y1="12" x2="19" y2="12" />
        </motion.svg>
      </motion.button>
    </div>
  )
}
