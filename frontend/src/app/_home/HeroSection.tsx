'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'

interface Particle {
  x: number; y: number; size: number; speed: number; delay: number
}

export default function HeroSection({ particles, mousePos }: {
  particles: Particle[]
  mousePos: { x: number; y: number }
}) {
  const [mounted, setMounted] = useState(false)
  useEffect(() => setMounted(true), [])

  if (!mounted) return <div className="min-h-screen" />

  return (
    <section className="relative min-h-screen flex items-center pt-24 overflow-hidden">
      <div className="absolute inset-0 pointer-events-none">
        {particles.map((p, i) => (
          <motion.div key={i}
            className="absolute rounded-full"
            style={{
              left: `${p.x * 100}%`, top: `${p.y * 100}%`,
              width: p.size, height: p.size,
              backgroundColor: 'rgba(255,255,255,0.08)',
              boxShadow: '0 0 6px rgba(255,255,255,0.04)',
            }}
            animate={{ y: [0, -20 - p.speed * 10, 0], opacity: [0.15, 0.4, 0.15] }}
            transition={{ duration: 4 + p.speed * 2, delay: p.delay, repeat: Infinity, ease: 'easeInOut' }}
          />
        ))}
        <div className="absolute top-1/3 right-0 w-[800px] h-[800px] rounded-full"
          style={{
            background: 'radial-gradient(circle, rgba(255,255,255,0.015) 0%, transparent 70%)',
            transform: `translate(${(mousePos.x - 0.5) * 20}px, ${(mousePos.y - 0.5) * 20}px)`,
            transition: 'transform 0.3s ease-out',
          }}
        />
        <div className="absolute -right-20 top-1/4 w-[500px] h-[500px] opacity-[0.03]"
          style={{
            background: 'radial-gradient(circle at 30% 50%, rgba(255,255,255,0.3) 0%, transparent 60%)',
            filter: 'blur(60px)',
          }}
        />
      </div>

      <div className="relative w-full max-w-[1440px] mx-auto px-6 grid lg:grid-cols-2 gap-12 items-center">
        <motion.div initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }}>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2, duration: 0.6 }}>
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-[10px] font-medium tracking-wider uppercase mb-6"
              style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)', backgroundColor: 'rgba(255,255,255,0.03)' }}
            >
              <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: '#EAEAEA' }} />
              AI-Powered Motorsport Intelligence
            </span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.8 }}
            className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-black tracking-tighter leading-none mb-6"
            style={{ color: '#EAEAEA' }}
          >
            The Global Motorsport
            <br />
            <span style={{
              background: 'linear-gradient(135deg, #EAEAEA 0%, rgba(255,255,255,0.4) 100%)',
              WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
            }}>
              Intelligence Platform
            </span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5, duration: 0.8 }}
            className="text-base leading-relaxed max-w-lg mb-8"
            style={{ color: '#8F8F8F' }}
          >
            Track performance. Rider talent. Engineering intelligence.
            <br />
            AI-powered motorsport ecosystem connecting teams, talent, and technology worldwide.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7, duration: 0.8 }}
            className="flex flex-wrap gap-4"
          >
            <Link href="/feed"
              className="px-8 py-3.5 rounded-xl text-sm font-semibold transition-all"
              style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = '#fff'}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = '#EAEAEA'}
            >
              Explore Feed
            </Link>
            <Link href="/auth/register?role=rider"
              className="px-8 py-3.5 rounded-xl text-sm font-medium transition-all"
              style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.12)' }}
              onMouseEnter={e => { e.currentTarget.style.color = '#EAEAEA'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.25)' }}
              onMouseLeave={e => { e.currentTarget.style.color = '#8F8F8F'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.12)' }}
            >
              Become Rider
            </Link>
            <Link href="/auth/register?role=company"
              className="px-8 py-3.5 rounded-xl text-sm font-medium transition-all"
              style={{ color: 'rgba(255,255,255,0.3)', border: '1px solid rgba(255,255,255,0.06)' }}
              onMouseEnter={e => { e.currentTarget.style.color = '#8F8F8F'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.12)' }}
              onMouseLeave={e => { e.currentTarget.style.color = 'rgba(255,255,255,0.3)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.06)' }}
            >
              Join Company
            </Link>
          </motion.div>

          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            transition={{ delay: 1, duration: 1 }}
            className="flex items-center gap-6 mt-12 text-[10px] uppercase tracking-[0.15em]"
            style={{ color: 'rgba(255,255,255,0.15)' }}
          >
            {['Real-Time Telemetry', 'AI Analytics', 'Global Network'].map(f => (
              <span key={f} className="flex items-center gap-2">
                <span className="w-1 h-1 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.3)' }} />
                {f}
              </span>
            ))}
          </motion.div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.6, duration: 1, ease: 'easeOut' }}
          className="hidden lg:flex items-center justify-center relative"
        >
          <div className="relative w-full max-w-[500px] aspect-[4/3]">
            <motion.div
              animate={{ y: [0, -12, 0] }}
              transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut' }}
              className="absolute inset-0 flex items-center justify-center"
            >
              <svg viewBox="0 0 600 400" className="w-full h-full" fill="none">
                <defs>
                  <linearGradient id="carGlow" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="rgba(255,255,255,0.06)" />
                    <stop offset="100%" stopColor="rgba(255,255,255,0.01)" />
                  </linearGradient>
                </defs>
                <motion.g
                  animate={{ x: [0, 3, 0] }}
                  transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
                >
                  <path d="M80 280 L120 200 L180 180 L420 180 L480 200 L520 280 L560 290 L560 310 L520 310 L500 290 L480 290 L440 310 L160 310 L120 290 L80 290 Z"
                    stroke="rgba(255,255,255,0.12)" strokeWidth="1" fill="url(#carGlow)" />
                  <path d="M180 250 Q190 230 210 230 L390 230 Q410 230 420 250 L420 280 L180 280 Z"
                    stroke="rgba(255,255,255,0.06)" strokeWidth="0.5" />
                  <ellipse cx="200" cy="310" rx="24" ry="10"
                    stroke="rgba(255,255,255,0.15)" strokeWidth="1.5" />
                  <ellipse cx="400" cy="310" rx="24" ry="10"
                    stroke="rgba(255,255,255,0.15)" strokeWidth="1.5" />
                  <line x1="220" y1="190" x2="240" y2="230"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
                  <line x1="260" y1="185" x2="270" y2="230"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
                  <line x1="300" y1="183" x2="300" y2="230"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
                  <line x1="340" y1="185" x2="330" y2="230"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
                  <line x1="380" y1="190" x2="360" y2="230"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
                </motion.g>
                <motion.g
                  animate={{ opacity: [0.3, 0.7, 0.3] }}
                  transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
                >
                  <line x1="120" y1="290" x2="520" y2="290"
                    stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" strokeDasharray="4 4" />
                </motion.g>
              </svg>
            </motion.div>

            <div className="absolute -bottom-4 left-1/2 -translate-x-1/2 flex gap-3">
              {['TELEMETRY', 'AI', 'NETWORK'].map(label => (
                <span key={label}
                  className="text-[8px] font-mono px-3 py-1 rounded-full uppercase tracking-widest"
                  style={{ color: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.04)', backgroundColor: 'rgba(255,255,255,0.02)' }}
                >
                  {label}
                </span>
              ))}
            </div>
          </div>
        </motion.div>
      </div>

      <motion.div
        animate={{ y: [0, 6, 0] }}
        transition={{ duration: 2, repeat: Infinity }}
        className="absolute bottom-8 left-1/2 -translate-x-1/2"
      >
        <div className="w-5 h-8 rounded-full flex items-start justify-center pt-2"
          style={{ border: '1px solid rgba(255,255,255,0.06)' }}
        >
          <div className="w-1 h-2 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.2)' }} />
        </div>
      </motion.div>
    </section>
  )
}
