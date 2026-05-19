'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useAuth } from '@/contexts/AuthContext'

export default function LoginPage() {
  const { signInWithGoogle } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [otpMode, setOtpMode] = useState(false)
  const [otp, setOtp] = useState(['', '', '', '', '', ''])

  return (
    <div className="min-h-screen flex bg-black relative overflow-hidden">
      <div className="grain-overlay" />
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black" />

      <div className="relative w-1/2 hidden lg:flex flex-col justify-center items-center p-16">
        <div className="relative">
          <div className="w-64 h-64 rounded-full border border-white/[0.04] absolute -top-32 -left-32" />
          <div className="w-96 h-96 rounded-full border border-white/[0.03] absolute -top-48 -left-48" />
          <div className="w-[500px] h-[500px] rounded-full border border-white/[0.02] absolute -top-[250px] -left-[250px]" />
          <div className="text-center relative z-10">
            <div className="w-24 h-24 mx-auto mb-8 relative">
              <div className="absolute inset-0 bg-white/10 rounded-full blur-xl animate-pulse" />
              <svg viewBox="0 0 100 100" className="w-full h-full relative z-10">
                <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" />
              </svg>
            </div>
            <h1 className="text-6xl font-black tracking-tighter mb-4">
              <span className="text-gradient">7963</span>
            </h1>
            <p className="text-lg text-white/30 font-light tracking-widest uppercase">The Future Of Motion</p>
            <div className="mt-12 space-y-3">
              {['AI-Powered Intelligence', 'Real-Time Telemetry', 'Global Motorsport Network'].map((f) => (
                <div key={f} className="flex items-center gap-3 text-white/25 text-sm">
                  <div className="w-1.5 h-1.5 rounded-full bg-white/40" />
                  {f}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="relative w-full lg:w-1/2 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          <div className="glass-card !p-8 !rounded-2xl">
            <div className="text-center mb-8">
              <div className="flex items-center justify-center gap-2 mb-4">
                <div className="w-8 h-8">
                  <svg viewBox="0 0 100 100" className="w-full h-full">
                    <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" />
                  </svg>
                </div>
                <span className="text-xl font-bold text-white">7963</span>
              </div>
              <h2 className="text-2xl font-bold text-white">
                {otpMode ? 'Enter Access Code' : 'Welcome Back'}
              </h2>
              <p className="text-white/35 text-sm mt-2">
                {otpMode ? 'Enter the 6-digit code sent to your device' : 'Sign in to your account'}
              </p>
            </div>

            {!otpMode ? (
              <form onSubmit={(e) => { e.preventDefault(); setOtpMode(true); }} className="space-y-5">
                <div>
                  <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Email</label>
                  <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                    className="input-futuristic" placeholder="your@email.com" required />
                </div>
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-xs uppercase tracking-widest text-white/35">Password</label>
                    <Link href="#" className="text-xs text-white/40 hover:text-white transition-colors">Forgot?</Link>
                  </div>
                  <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                    className="input-futuristic" placeholder="••••••••" required />
                </div>
                <div className="flex items-center gap-3">
                  <input type="checkbox" id="remember" className="w-4 h-4 rounded border-white/20 bg-transparent" />
                  <label htmlFor="remember" className="text-xs text-white/35">Remember device</label>
                </div>
                <button type="submit" className="btn-primary w-full">Sign In</button>
                <div className="hud-divider"><span>Or continue with</span></div>
                <div className="grid grid-cols-1 gap-3">
                  <button onClick={signInWithGoogle} className="btn-ghost text-xs !px-4 !py-2.5">Continue with Google</button>
                </div>
                <p className="text-center text-xs text-white/25">
                  No account?{' '}
                  <Link href="/auth/register" className="text-white hover:underline">Create one</Link>
                </p>
              </form>
            ) : (
              <div className="space-y-6">
                <div className="flex justify-center gap-3">
                  {otp.map((digit, i) => (
                    <input key={i} type="text" maxLength={1} value={digit}
                      onChange={(e) => {
                        const val = e.target.value.replace(/\D/g, '')
                        const newOtp = [...otp]
                        newOtp[i] = val
                        setOtp(newOtp)
                        if (val && i < 5) document.getElementById(`otp-${i + 1}`)?.focus()
                      }}
                      id={`otp-${i}`}
                      className="w-12 h-14 text-center text-xl font-bold bg-white/5 border border-white/10 rounded-lg focus:border-white focus:shadow-[0_0_15px_rgba(255,255,255,0.1)] outline-none text-white transition-all" />
                  ))}
                </div>
                <button className="btn-primary w-full">Verify & Sign In</button>
                <button onClick={() => setOtpMode(false)} className="btn-ghost w-full text-xs">Back to login</button>
                <p className="text-center text-xs text-white/25">
                  Didn&apos;t receive code?{' '}<button className="text-white hover:underline bg-transparent border-none cursor-pointer text-xs">Resend</button>
                </p>
              </div>
            )}
          </div>

          <div className="flex items-center justify-center gap-6 mt-8">
            {['SYSTEM', 'SECURE', 'ENCRYPTED'].map((s) => (
              <span key={s} className="text-[10px] uppercase tracking-[0.2em] text-white/10">{s}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
