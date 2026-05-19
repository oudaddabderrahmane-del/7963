'use client'

import { motion } from 'framer-motion'
import BottomSheet from './BottomSheet'

interface ChatBottomSheetProps {
  open: boolean
  onClose: () => void
  onAttachImage: () => void
  onAttachVoice: () => void
  onAttachGIF: () => void
  onAttachFile: () => void
}

const ATTACHMENT_ITEMS = [
  { label: 'Image', icon: 'M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z', action: 'onAttachImage' },
  { label: 'Voice', icon: 'M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3zM19 10v2a7 7 0 01-14 0v-2', action: 'onAttachVoice' },
  { label: 'GIF', icon: 'M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z', action: 'onAttachGIF' },
  { label: 'File', icon: 'M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z', action: 'onAttachFile' },
]

export default function ChatBottomSheet({ open, onClose, onAttachImage, onAttachVoice, onAttachGIF, onAttachFile }: ChatBottomSheetProps) {
  const handlers: Record<string, () => void> = {
    onAttachImage,
    onAttachVoice,
    onAttachGIF,
    onAttachFile,
  }

  return (
    <BottomSheet open={open} onClose={onClose} title="Add Attachment">
      <div className="px-5 py-2 pb-8">
        <div className="grid grid-cols-4 gap-4">
          {ATTACHMENT_ITEMS.map(item => (
            <button
              key={item.label}
              onClick={() => { handlers[item.action](); onClose() }}
              className="flex flex-col items-center gap-2 p-4 rounded-xl transition-all"
              style={{ backgroundColor: 'rgba(255,255,255,0.03)' }}
              onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)' }}
              onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.03)' }}
            >
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="1.5">
                <path d={item.icon} />
              </svg>
              <span className="text-[10px] font-medium" style={{ color: '#8F8F8F' }}>{item.label}</span>
            </button>
          ))}
        </div>
      </div>
    </BottomSheet>
  )
}
