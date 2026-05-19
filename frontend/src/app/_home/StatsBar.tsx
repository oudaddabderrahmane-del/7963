'use client'

import { useEffect, useState, useRef } from 'react'
import { motion } from 'framer-motion'

const STATS = [
  { value: 50, suffix: 'K+', label: 'Active Riders', desc: 'Professional and amateur' },
  { value: 12, suffix: 'K+', label: 'Vehicles in Database', desc: 'Cars, bikes, and more' },
  { value: 2, suffix: 'M+', label: 'Telemetry Sessions', desc: 'Data points analyzed' },
  { value: 180, suffix: '+', label: 'Countries', desc: 'Global reach' },
]

function AnimatedCounter({ target, suffix }: { target: number; suffix: string }) {
  const [count, setCount] = useState(0)
  const ref = useRef<HTMLDivElement>(null)
  const [inView, setInView] = useState(false)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    const observer = new IntersectionObserver(
      ([entry]) => { if (entry.isIntersecting) { setInView(true); observer.disconnect() } },
      { threshold: 0.3 }
    )
    observer.observe(el)
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    if (!inView) return
    let start = 0
    const duration = 1200
    const step = Math.ceil(target / (duration / 16))
    const timer = setInterval(() => {
      start += step
      if (start >= target) { setCount(target); clearInterval(timer) }
      else setCount(start)
    }, 16)
    return () => clearInterval(timer)
  }, [inView, target])

  return (
    <div ref={ref}>
      <span className="text-2xl sm:text-3xl md:text-4xl font-bold font-mono" style={{ color: '#EAEAEA' }}>
        {count}
        <span style={{ color: '#8F8F8F' }}>{suffix}</span>
      </span>
    </div>
  )
}

export default function StatsBar() {
  return (
    <section>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {STATS.map((s, i) => (
          <motion.div
            key={s.label}
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: i * 0.1, duration: 0.5 }}
            className="relative rounded-2xl p-5 text-center overflow-hidden"
            style={{
              backgroundColor: '#111111',
              border: '1px solid rgba(255,255,255,0.08)',
            }}
          >
            <div className="absolute inset-0 pointer-events-none"
              style={{ background: 'linear-gradient(180deg, rgba(255,255,255,0.02) 0%, transparent 100%)' }}
            />
            <AnimatedCounter target={s.value} suffix={s.suffix} />
            <p className="text-xs font-semibold mt-2 uppercase tracking-wider" style={{ color: '#EAEAEA' }}>{s.label}</p>
            <p className="text-[9px] mt-1" style={{ color: '#8F8F8F' }}>{s.desc}</p>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
