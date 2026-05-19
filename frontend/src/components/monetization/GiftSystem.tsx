'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import BottomSheet from '@/components/mobile/BottomSheet'

interface Gift {
  id: string
  name: string
  icon: string
  price: number
}

const GIFTS: Gift[] = [
  { id: 'rose', name: 'Rose', icon: '🌹', price: 1 },
  { id: 'fire', name: 'Fire', icon: '🔥', price: 3 },
  { id: 'crown', name: 'Crown', icon: '👑', price: 5 },
  { id: 'rocket', name: 'Rocket', icon: '🚀', price: 10 },
  { id: 'diamond', name: 'Diamond', icon: '💎', price: 25 },
  { id: 'trophy', name: 'Trophy', icon: '🏆', price: 50 },
  { id: 'supercar', name: 'Supercar', icon: '🏎️', price: 100 },
  { id: 'helicopter', name: 'Helicopter', icon: '🚁', price: 250 },
]

interface GiftSystemProps {
  open: boolean
  onClose: () => void
  onSendGift: (gift: Gift) => void
}

export default function GiftSystem({ open, onClose, onSendGift }: GiftSystemProps) {
  const [selected, setSelected] = useState<Gift | null>(null)

  const handleSend = () => {
    if (!selected) return
    onSendGift(selected)
    setSelected(null)
    onClose()
  }

  return (
    <BottomSheet open={open} onClose={onClose} title="Send a Gift">
      <div className="px-5 py-2">
        <div className="grid grid-cols-4 gap-3 mb-4">
          {GIFTS.map(gift => (
            <motion.button
              key={gift.id}
              whileTap={{ scale: 0.9 }}
              onClick={() => setSelected(gift)}
              className="flex flex-col items-center gap-1 p-3 rounded-xl transition-all"
              style={{
                backgroundColor: selected?.id === gift.id ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.03)',
                border: `1px solid ${selected?.id === gift.id ? 'rgba(255,255,255,0.15)' : 'rgba(255,255,255,0.04)'}`,
              }}
            >
              <span className="text-2xl">{gift.icon}</span>
              <span className="text-[9px] font-medium" style={{ color: '#8F8F8F' }}>{gift.name}</span>
              <span className="text-[9px] font-mono font-bold" style={{ color: '#EAEAEA' }}>${gift.price}</span>
            </motion.button>
          ))}
        </div>

        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={handleSend}
          disabled={!selected}
          className="w-full py-3 rounded-xl text-xs font-bold transition-all disabled:opacity-30"
          style={{ backgroundColor: selected ? '#EAEAEA' : 'rgba(255,255,255,0.06)', color: selected ? '#090909' : '#8F8F8F' }}
        >
          {selected ? `Send ${selected.icon} ${selected.name} ($${selected.price})` : 'Select a gift'}
        </motion.button>
      </div>
    </BottomSheet>
  )
}
