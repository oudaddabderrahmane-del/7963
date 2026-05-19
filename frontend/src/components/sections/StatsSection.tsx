'use client'

import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'
import { Gauge, Users, Car, Zap, Cpu, Radio } from 'lucide-react'

const stats = [
  { icon: Users, value: '2.4M+', label: 'Active Users' },
  { icon: Car, value: '50K+', label: 'Vehicles Tracked' },
  { icon: Gauge, value: '1.2B+', label: 'Data Points/Day' },
  { icon: Radio, value: '15K+', label: 'Live Streams/Month' },
  { icon: Cpu, value: '99.9%', label: 'Uptime' },
  { icon: Zap, value: '<5ms', label: 'Avg. Response' },
]

function AnimatedCounter({ value }: { value: string }) {
  const isNumeric = /[\d.]+/.test(value)

  if (!isNumeric) {
    return (
      <motion.span
        className="text-4xl md:text-5xl font-black tracking-tight"
        initial={{ opacity: 0, scale: 0.5 }}
        whileInView={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.6, ease: 'easeOut' }}
      >
        <span className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
          {value}
        </span>
      </motion.span>
    )
  }

  const num = parseFloat(value.replace(/[^\d.]/g, ''))
  const suffix = value.replace(/[\d.]+/g, '')
  const ref = useRef(null)
  const isInView = useInView(ref, { once: true })

  return (
    <motion.span
      ref={ref}
      className="text-4xl md:text-5xl font-black tracking-tight"
    >
      <motion.span
        className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent inline-block"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <CountUp to={num} suffix={suffix} isInView={isInView} />
      </motion.span>
    </motion.span>
  )
}

function CountUp({
  to,
  suffix,
  isInView,
}: {
  to: number
  suffix: string
  isInView: boolean
}) {
  const ref = useRef<HTMLSpanElement>(null)

  const startCount = useRef(0)
  const frameRef = useRef(0)

  if (isInView && ref.current) {
    const duration = 2000
    const start = performance.now()

    function animateCount(currentTime: number) {
      const elapsed = currentTime - start
      const progress = Math.min(elapsed / duration, 1)
      const eased = 1 - Math.pow(1 - progress, 3)
      const current = Math.floor(eased * to)

      if (ref.current) {
        const formatted =
          current >= 1000
            ? (current / 1000).toFixed(1).replace(/\.0$/, '') + 'K'
            : current.toLocaleString()
        ref.current.textContent = formatted + suffix
      }

      if (progress < 1) {
        frameRef.current = requestAnimationFrame(animateCount)
      }
    }

    frameRef.current = requestAnimationFrame(animateCount)
  }

  return <span ref={ref}>0{suffix}</span>
}

export default function StatsSection() {
  return (
    <section className="relative py-24 overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-cyan-950/5 to-transparent" />

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-5xl font-bold mb-4">
            Built for{' '}
            <span className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              Scale
            </span>
          </h2>
          <p className="text-gray-500 text-lg max-w-2xl mx-auto">
            Enterprise infrastructure powering the next generation of automotive and motorsport technology
          </p>
        </motion.div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-8">
          {stats.map((stat, index) => {
            const Icon = stat.icon
            return (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1, duration: 0.5 }}
                viewport={{ once: true }}
                className="text-center group"
              >
                <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-cyan-500/5 border border-cyan-500/10 mb-4 group-hover:border-cyan-500/30 group-hover:bg-cyan-500/10 transition-all duration-300">
                  <Icon className="w-5 h-5 text-cyan-400" />
                </div>
                <AnimatedCounter value={stat.value} />
                <p className="text-gray-500 text-sm mt-1 font-mono">
                  {stat.label}
                </p>
              </motion.div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
