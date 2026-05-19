'use client'

import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'
import {
  Gauge,
  Radio,
  Cpu,
  BrainCircuit,
  Globe,
  Gamepad2,
  Wrench,
  TrendingUp,
} from 'lucide-react'

const features = [
  {
    icon: Gauge,
    title: 'Real-Time Telemetry',
    description:
      'Ultra-low latency telemetry streaming with sub-5ms data ingestion from thousands of vehicles simultaneously.',
    gradient: 'from-cyan-400 to-blue-500',
    stats: '1.2B data points/day',
  },
  {
    icon: Radio,
    title: 'Live Streaming',
    description:
      'Professional-grade livestreaming platform with multi-angle support, instant replays, and interactive chat.',
    gradient: 'from-purple-400 to-pink-500',
    stats: '15K streams/month',
  },
  {
    icon: Cpu,
    title: 'AI Analytics',
    description:
      'Deep learning models for performance prediction, driving analysis, and real-time race strategy optimization.',
    gradient: 'from-green-400 to-emerald-500',
    stats: '99.7% accuracy',
  },
  {
    icon: BrainCircuit,
    title: 'AI Recommendations',
    description:
      'Personalized content discovery engine using collaborative filtering and semantic vector search.',
    gradient: 'from-orange-400 to-red-500',
    stats: '<10ms inference',
  },
  {
    icon: Globe,
    title: 'Global Network',
    description:
      'Edge-optimized CDN with Points of Presence worldwide ensuring <50ms latency for all users.',
    gradient: 'from-blue-400 to-indigo-500',
    stats: '15 PoPs worldwide',
  },
  {
    icon: Gamepad2,
    title: 'Sim Racing Integration',
    description:
      'Direct integration with all major sim racing platforms for telemetry, lap analysis, and competitive ranking.',
    gradient: 'from-pink-400 to-rose-500',
    stats: '10+ sims supported',
  },
  {
    icon: Wrench,
    title: 'Engineering Hub',
    description:
      'Collaborative engineering workspace with CAD viewing, parts database, build tracking, and community knowledge.',
    gradient: 'from-teal-400 to-cyan-500',
    stats: '50K+ projects',
  },
  {
    icon: TrendingUp,
    title: 'Performance Culture',
    description:
      'Social platform built for enthusiasts with skill-based ranking, achievements, and competitive leaderboards.',
    gradient: 'from-violet-400 to-purple-500',
    stats: '2.4M+ users',
  },
]

function FeatureCard({
  feature,
  index,
}: {
  feature: (typeof features)[0]
  index: number
}) {
  const cardRef = useRef<HTMLDivElement>(null)
  const isInView = useInView(cardRef, { once: true, margin: '-50px' })
  const Icon = feature.icon

  return (
    <motion.div
      ref={cardRef}
      initial={{ opacity: 0, y: 40 }}
      animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 40 }}
      transition={{ delay: index * 0.1, duration: 0.5, ease: 'easeOut' }}
      className="group relative"
    >
      <div className="relative p-6 rounded-2xl border border-white/5 bg-gradient-to-b from-white/[0.03] to-transparent hover:border-white/10 transition-all duration-500">
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-b from-transparent via-transparent to-white/[0.02] opacity-0 group-hover:opacity-100 transition-opacity duration-500" />

        <div className="relative z-10">
          <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-white/[0.03] border border-white/5 mb-4 group-hover:border-white/10 transition-all">
            <Icon className="w-5 h-5 text-gray-400 group-hover:text-white transition-colors" />
          </div>

          <h3 className="text-lg font-semibold text-white/90 mb-2 group-hover:text-white transition-colors">
            {feature.title}
          </h3>

          <p className="text-sm text-gray-500 leading-relaxed mb-4">
            {feature.description}
          </p>

          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
            <span className="text-xs text-gray-600 font-mono">
              {feature.stats}
            </span>
          </div>
        </div>

        <div
          className="absolute -inset-px rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
          style={{
            background: `linear-gradient(135deg, rgba(0,245,255,0.05), transparent 50%, rgba(0,100,255,0.05))`,
          }}
        />
      </div>
    </motion.div>
  )
}

export default function FeaturesSection() {
  return (
    <section className="relative py-24 overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-cyan-950/5 via-transparent to-cyan-950/5" />

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-5xl font-bold mb-4">
            Everything You Need.{' '}
            <span className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              Nothing You Don&apos;t.
            </span>
          </h2>
          <p className="text-gray-500 text-lg max-w-2xl mx-auto">
            A comprehensive platform built from the ground up for the future of motion
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <FeatureCard key={index} feature={feature} index={index} />
          ))}
        </div>
      </div>
    </section>
  )
}
