'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import BottomSheet from '@/components/mobile/BottomSheet'

const QUICK_AMOUNTS = [1, 3, 5, 10, 25, 50]

interface SuperChatProps {
  onSend: (amount: number, message: string) => void
  open: boolean
  onClose: () => void
}

export default function SuperChat({ onSend, open, onClose }: SuperChatProps) {
  const [amount, setAmount] = useState(5)
  const [customAmount, setCustomAmount] = useState('')
  const [message, setMessage] = useState('')
  const [custom, setCustom] = useState(false)

  const handleSend = () => {
    const final = custom ? parseFloat(customAmount) : amount
    if (isNaN(final) || final <= 0) return
    onSend(final, message.trim())
    setMessage('')
    setAmount(5)
    setCustomAmount('')
    setCustom(false)
    onClose()
  }

  return (
    <BottomSheet open={open} onClose={onClose} title="Super Chat">
      <div className="px-5 py-2 space-y-4">
        <p className="text-[11px]" style={{ color: '#8F8F8F' }}>Your message will be highlighted in the live chat</p>

        <div>
          <p className="text-[10px] font-semibold mb-2 uppercase tracking-wider" style={{ color: '#8F8F8F' }}>Amount</p>
          <div className="flex flex-wrap gap-2">
            {QUICK_AMOUNTS.map(a => (
              <button
                key={a}
                onClick={() => { setAmount(a); setCustom(false) }}
                className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${!custom && amount === a ? 'text-white' : 'text-white/50'}`}
                style={{
                  backgroundColor: !custom && amount === a ? 'rgba(255,255,255,0.1)' : 'rgba(255,255,255,0.04)',
                  border: `1px solid ${!custom && amount === a ? 'rgba(255,255,255,0.2)' : 'rgba(255,255,255,0.06)'}`,
                }}
              >
                ${a}
              </button>
            ))}
            <button
              onClick={() => setCustom(true)}
              className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${custom ? 'text-white' : 'text-white/50'}`}
              style={{
                backgroundColor: custom ? 'rgba(255,255,255,0.1)' : 'rgba(255,255,255,0.04)',
                border: `1px solid ${custom ? 'rgba(255,255,255,0.2)' : 'rgba(255,255,255,0.06)'}`,
              }}
            >
              Custom
            </button>
          </div>
        </div>

        {custom && (
          <input
            type="number"
            value={customAmount}
            onChange={e => setCustomAmount(e.target.value)}
            placeholder="Enter amount..."
            className="w-full px-4 py-2.5 rounded-xl text-sm outline-none"
            style={{ backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#EAEAEA' }}
          />
        )}

        <textarea
          value={message}
          onChange={e => setMessage(e.target.value)}
          placeholder="Write a message..."
          rows={3}
          className="w-full px-4 py-2.5 rounded-xl text-sm outline-none resize-none"
          style={{ backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#EAEAEA' }}
        />

        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={handleSend}
          disabled={!message.trim()}
          className="w-full py-3 rounded-xl text-xs font-bold transition-all disabled:opacity-30"
          style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
        >
          Send ${custom ? (customAmount || '0') : amount}
        </motion.button>
      </div>
    </BottomSheet>
  )
}

interface SuperChatMessageProps {
  amount: number
  message: string
  userName: string
}

export function SuperChatMessage({ amount, message, userName }: SuperChatMessageProps) {
  const highlight = amount >= 50 ? 'rgba(255,255,255,0.1)' : amount >= 10 ? 'rgba(255,255,255,0.06)' : 'rgba(255,255,255,0.03)'

  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      className="px-3 py-2 rounded-xl my-1"
      style={{ backgroundColor: highlight, border: '1px solid rgba(255,255,255,0.06)' }}
    >
      <div className="flex items-center justify-between mb-1">
        <span className="text-[10px] font-semibold" style={{ color: '#EAEAEA' }}>{userName}</span>
        <span className="text-[9px] font-mono font-bold" style={{ color: amount >= 25 ? '#EAEAEA' : '#8F8F8F' }}>${amount}</span>
      </div>
      <p className="text-xs" style={{ color: '#8F8F8F' }}>{message}</p>
    </motion.div>
  )
}
