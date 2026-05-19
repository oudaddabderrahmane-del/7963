'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

const INTERESTS = [
  'MotoGP', 'Formula 1', 'Rally', 'Drift', 'Superbikes', 'Custom Builds',
  'Electric', 'Classic', 'Track Days', 'Racing', 'Mechanics', 'Technology',
]

export default function InterestsPage() {
  const router = useRouter()
  const [selected, setSelected] = useState<string[]>([])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const toggle = (interest: string) => {
    setSelected(prev => prev.includes(interest) ? prev.filter(i => i !== interest) : [...prev, interest])
  }

  const handleNext = async () => {
    setSaving(true)
    setError(null)
    try {
      await apiClient.post('/api/v1/users/interests', { interests: selected })
      router.push('/onboarding/invite')
    } catch {
      setError('Failed to save interests')
    } finally {
      setSaving(false)
    }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
      <h1 className="text-2xl font-bold text-[#EAEAEA] mb-2">Select your interests</h1>
      <p className="text-[#8F8F8F] text-sm mb-8">Pick what you&apos;re passionate about</p>

      <div className="grid grid-cols-2 gap-3 mb-8">
        {INTERESTS.map((interest, i) => {
          const isSelected = selected.includes(interest)
          return (
            <motion.button
              key={interest}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
              onClick={() => toggle(interest)}
              className={`relative p-4 rounded-2xl border text-left transition-all ${
                isSelected
                  ? 'bg-white/[0.06] border-[#EAEAEA] text-[#EAEAEA]'
                  : 'bg-[#111111] border-white/[0.08] text-[#8F8F8F] hover:border-white/20'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">{interest}</span>
                {isSelected && (
                  <div className="w-5 h-5 rounded-full bg-[#EAEAEA] flex items-center justify-center">
                    <svg className="w-3 h-3 text-[#090909]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                      <polyline points="20 6 9 17 4 12" />
                    </svg>
                  </div>
                )}
              </div>
            </motion.button>
          )
        })}
      </div>

      <div className="flex items-center justify-between mb-6">
        <span className="text-sm text-[#8F8F8F]">{selected.length} selected</span>
      </div>

      {error && <p className="text-sm text-red-400 mb-4">{error}</p>}

      <button
        onClick={handleNext}
        disabled={selected.length === 0 || saving}
        className="w-full px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] disabled:opacity-40 hover:bg-white transition-all"
      >
        {saving ? 'Saving...' : 'Next'}
      </button>
    </motion.div>
  )
}
