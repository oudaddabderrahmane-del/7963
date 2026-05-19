'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useAuth } from '@/contexts/AuthContext'

const accountTypes = [
  {
    id: 'fan',
    title: 'Fan',
    tag: 'EXPLORER',
    desc: 'Discover motorsport content, follow riders, watch live streams, and be part of the community.',
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-10 h-10">
        <path d="M22 12h-4l-3 9L9 3l-3 9H2" strokeLinecap="round" strokeLinejoin="round"/>
      </svg>
    ),
    features: ['Personalized Feed', 'Live Streaming', 'Community Access', 'Basic Analytics'],
  },
  {
    id: 'rider',
    title: 'Rider',
    tag: 'ATHLETE',
    desc: 'Showcase your performance, upload telemetry, grow your fanbase, and find sponsors.',
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-10 h-10">
        <circle cx="12" cy="12" r="10" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M12 6v6l4 2" strokeLinecap="round" strokeLinejoin="round"/>
      </svg>
    ),
    features: ['Telemetry Upload', 'Performance AI', 'Sponsor Matching', 'Career Dashboard'],
  },
  {
    id: 'company',
    title: 'Company',
    tag: 'ENTERPRISE',
    desc: 'Recruit top talent, sponsor creators, manage championships, and access B2B analytics.',
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-10 h-10">
        <rect x="2" y="7" width="20" height="14" rx="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M16 7V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v2" strokeLinecap="round" strokeLinejoin="round"/>
      </svg>
    ),
    features: ['Talent Recruitment', 'Sponsorship Tools', 'B2B Analytics', 'Championship Management'],
  },
]

export default function RegisterPage() {
  const { signInWithGoogle } = useAuth()
  const [step, setStep] = useState<'choose' | 'form'>('choose')
  const [selected, setSelected] = useState<string | null>(null)
  const [form, setForm] = useState({ name: '', email: '', password: '', confirmPassword: '' })

  const current = accountTypes.find((a) => a.id === selected)

  if (step === 'form' && current) {
    return (
      <div className="min-h-screen flex bg-black relative">
        <div className="grain-overlay" />
        <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black" />
        <div className="relative w-full max-w-md mx-auto flex items-center justify-center p-8">
          <div className="glass-card !p-8 !rounded-2xl w-full">
            <button onClick={() => setStep('choose')} className="flex items-center gap-2 text-white/35 hover:text-white/70 text-sm mb-6 transition-colors bg-transparent border-none cursor-pointer">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>Back
            </button>
            <div className="text-center mb-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-2xl flex items-center justify-center bg-white/[0.06] border border-white/10">
                <div className="text-white">{current.icon}</div>
              </div>
              <h2 className="text-2xl font-bold text-white">Create {current.title} Account</h2>
              <p className="text-white/35 text-sm mt-2">{current.desc}</p>
            </div>
            <form onSubmit={(e) => e.preventDefault()} className="space-y-4">
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">
                  {current.id === 'company' ? 'Company Name' : 'Full Name'}
                </label>
                <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
                  className="input-futuristic" placeholder={current.id === 'company' ? 'Enter company name' : 'John Doe'} required />
              </div>
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Email</label>
                <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })}
                  className="input-futuristic" placeholder="your@email.com" required />
              </div>
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Password</label>
                <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })}
                  className="input-futuristic" placeholder="••••••••" required />
              </div>
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Confirm Password</label>
                <input type="password" value={form.confirmPassword} onChange={(e) => setForm({ ...form, confirmPassword: e.target.value })}
                  className="input-futuristic" placeholder="••••••••" required />
              </div>
              <div className="flex items-start gap-3">
                <input type="checkbox" id="terms" className="w-4 h-4 mt-0.5 rounded border-white/20 bg-transparent" />
                <label htmlFor="terms" className="text-xs text-white/35">
                  I agree to the{' '}<Link href="#" className="text-white hover:underline">Terms of Service</Link>{' '}
                  and{' '}<Link href="#" className="text-white hover:underline">Privacy Policy</Link>
                </label>
              </div>
              <button type="submit" className="btn-primary w-full">Create Account</button>
              <div className="hud-divider"><span>Or</span></div>
              <button onClick={signInWithGoogle} type="button" className="btn-ghost w-full text-xs">Continue with Google</button>
              <p className="text-center text-xs text-white/25">
                Already have an account?{' '}<Link href="/auth/login" className="text-white hover:underline">Sign in</Link>
              </p>
            </form>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex bg-black relative">
      <div className="grain-overlay" />
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black" />

      <div className="relative w-full max-w-5xl mx-auto flex flex-col items-center justify-center p-8">
        <div className="text-center mb-12">
          <div className="w-16 h-16 mx-auto mb-4 relative">
            <div className="absolute inset-0 bg-white/10 rounded-full blur-xl animate-pulse" />
            <svg viewBox="0 0 100 100" className="w-full h-full relative">
              <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" className="animate-spin-slow" style={{ animationDuration: '20s', transformOrigin: 'center' }} />
            </svg>
          </div>
          <h1 className="text-5xl font-black tracking-tighter mb-3">
            <span className="text-gradient">Join 7963</span>
          </h1>
          <p className="text-white/35 text-lg max-w-md mx-auto">Choose your account type to get started</p>
        </div>

        <div className="grid md:grid-cols-3 gap-6 w-full">
          {accountTypes.map((type) => (
            <button key={type.id}
              onClick={() => { setSelected(type.id); setStep('form'); }}
              className="glass-card !p-8 text-left group cursor-pointer border border-transparent hover:border-white/20">
              <span className="inline-flex items-center px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-[0.15em] mb-4 bg-white/[0.06] text-white border border-white/10">
                {type.tag}
              </span>
              <div className="mb-4 text-white">{type.icon}</div>
              <h3 className="text-xl font-bold text-white mb-2">{type.title}</h3>
              <p className="text-sm text-white/35 leading-relaxed mb-6">{type.desc}</p>
              <ul className="space-y-2">
                {type.features.map((f) => (
                  <li key={f} className="flex items-center gap-2 text-xs text-white/25">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2">
                      <polyline points="20 6 9 17 4 12" />
                    </svg>
                    {f}
                  </li>
                ))}
              </ul>
              <div className="mt-6 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-white">
                Get Started
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M5 12h14M12 5l7 7-7 7" />
                </svg>
              </div>
            </button>
          ))}
        </div>

        <p className="text-center text-sm text-white/25 mt-8">
          Already have an account?{' '}<Link href="/auth/login" className="text-white hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  )
}
