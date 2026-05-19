'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

const ROLES = ['Fan', 'Rider', 'Company', 'Mechanic']

const COUNTRIES = [
  'Morocco', 'France', 'Japan', 'UK', 'Germany', 'Italy', 'USA', 'Spain',
  'Netherlands', 'Brazil', 'Australia', 'India', 'UAE', 'Portugal', 'Belgium',
]

export default function ProfilePage() {
  const router = useRouter()
  const { user } = useAuth()

  const [name, setName] = useState('')
  const [username, setUsername] = useState('')
  const [bio, setBio] = useState('')
  const [role, setRole] = useState('Fan')
  const [country, setCountry] = useState('')
  const [profileImage, setProfileImage] = useState<string | null>(null)
  const [usernameAvailable, setUsernameAvailable] = useState<boolean | null>(null)
  const [checkingUsername, setCheckingUsername] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const saved = localStorage.getItem('onboarding_profile')
    if (saved) {
      try {
        const p = JSON.parse(saved)
        setName(p.name || '')
        setUsername(p.username || '')
        setBio(p.bio || '')
        setRole(p.role || 'Fan')
        setCountry(p.country || '')
      } catch { /* ignore */ }
    }
  }, [])

  useEffect(() => {
    if (!username || username.length < 3) { setUsernameAvailable(null); return }
    setCheckingUsername(true)
    const timer = setTimeout(async () => {
      try {
        const { data } = await apiClient.get(`/api/v1/users/check-username?username=${username}`)
        setUsernameAvailable(data.available)
      } catch {
        setUsernameAvailable(null)
      } finally {
        setCheckingUsername(false)
      }
    }, 500)
    return () => clearTimeout(timer)
  }, [username])

  const saveToLocal = () => {
    localStorage.setItem('onboarding_profile', JSON.stringify({ name, username, bio, role, country }))
  }

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = () => setProfileImage(reader.result as string)
      reader.readAsDataURL(file)
    }
  }

  const handleNext = async () => {
    if (!name || !username) return
    setSaving(true)
    setError(null)
    saveToLocal()
    try {
      await apiClient.put('/api/v1/profile/update', { name, username, bio, role: role.toLowerCase(), country })
      router.push('/onboarding/interests')
    } catch {
      setError('Failed to save profile')
    } finally {
      setSaving(false)
    }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
      <h1 className="text-2xl font-bold text-[#EAEAEA] mb-2">Set up your profile</h1>
      <p className="text-[#8F8F8F] text-sm mb-8">Tell us about yourself</p>

      <div className="flex flex-col items-center mb-8">
        <div className="w-20 h-20 rounded-full bg-[#111111] border-2 border-white/[0.08] flex items-center justify-center text-2xl overflow-hidden mb-3">
          {profileImage ? <img src={profileImage} alt="" className="w-full h-full object-cover" /> : '👤'}
        </div>
        <label className="text-xs text-[#8F8F8F] cursor-pointer hover:text-[#EAEAEA] transition-colors">
          Upload photo
          <input type="file" accept="image/*" className="hidden" onChange={handleImageUpload} />
        </label>
      </div>

      <div className="space-y-5">
        <div>
          <label className="block text-xs text-[#8F8F8F] mb-2">Name</label>
          <input
            type="text"
            value={name}
            onChange={e => setName(e.target.value)}
            placeholder="Your name"
            className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
          />
        </div>

        <div>
          <label className="block text-xs text-[#8F8F8F] mb-2">Username</label>
          <div className="relative">
            <input
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value.replace(/[^a-z0-9_]/g, ''))}
              placeholder="username"
              className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20 pr-10"
            />
            <div className="absolute right-3 top-1/2 -translate-y-1/2">
              {checkingUsername && <div className="w-4 h-4 rounded-full border-2 border-[#8F8F8F] border-t-transparent animate-spin" />}
              {!checkingUsername && usernameAvailable === true && <span className="text-green-400 text-sm">✓</span>}
              {!checkingUsername && usernameAvailable === false && <span className="text-red-400 text-sm">✗</span>}
            </div>
          </div>
          {usernameAvailable === false && <p className="text-xs text-red-400 mt-1">Username taken</p>}
        </div>

        <div>
          <label className="block text-xs text-[#8F8F8F] mb-2">Bio</label>
          <textarea
            value={bio}
            onChange={e => setBio(e.target.value)}
            placeholder="Tell us about yourself..."
            rows={3}
            className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20 resize-none"
          />
        </div>

        <div>
          <label className="block text-xs text-[#8F8F8F] mb-2">Role</label>
          <div className="flex gap-2">
            {ROLES.map(r => (
              <button
                key={r}
                onClick={() => setRole(r)}
                className={`flex-1 px-3 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider transition-all ${
                  role === r ? 'bg-[#EAEAEA] text-[#090909]' : 'bg-white/[0.04] border border-white/[0.08] text-[#8F8F8F] hover:text-[#EAEAEA]'
                }`}
              >
                {r}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-xs text-[#8F8F8F] mb-2">Country</label>
          <select
            value={country}
            onChange={e => setCountry(e.target.value)}
            className="w-full px-4 py-2.5 bg-white/[0.04] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm focus:outline-none focus:border-white/20"
          >
            <option value="">Select country</option>
            {COUNTRIES.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
      </div>

      {error && <p className="text-sm text-red-400 mt-4">{error}</p>}

      <button
        onClick={handleNext}
        disabled={!name || !username || saving}
        className="w-full mt-8 px-6 py-3 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] disabled:opacity-40 hover:bg-white transition-all"
      >
        {saving ? 'Saving...' : 'Next'}
      </button>
    </motion.div>
  )
}
