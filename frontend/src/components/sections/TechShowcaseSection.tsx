'use client'

import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'
import {
  Database,
  Cloud,
  Shield,
  Zap,
  Server,
  Network,
} from 'lucide-react'

const techs = [
  {
    icon: Zap,
    label: 'FastAPI',
    desc: 'Async Python backend',
    color: 'from-cyan-400 to-blue-500',
  },
  {
    icon: Database,
    label: 'PostgreSQL',
    desc: 'Distributed database',
    color: 'from-blue-400 to-indigo-500',
  },
  {
    icon: Server,
    label: 'Redis',
    desc: 'In-memory cache layer',
    color: 'from-red-400 to-orange-500',
  },
  {
    icon: Network,
    label: 'Elasticsearch',
    desc: 'Ultra-fast search',
    color: 'from-green-400 to-emerald-500',
  },
  {
    icon: Cloud,
    label: 'Docker',
    desc: 'Containerized deploy',
    color: 'from-blue-400 to-cyan-500',
  },
  {
    icon: Shield,
    label: 'AI/ML',
    desc: 'Intelligent engine',
    color: 'from-purple-400 to-pink-500',
  },
]

function TechBadge({
  tech,
  index,
}: {
  tech: (typeof techs)[0]
  index: number
}) {
  const Icon = tech.icon

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.08, duration: 0.4 }}
      viewport={{ once: true }}
      className="group relative"
    >
      <div className="relative px-5 py-4 rounded-xl border border-white/5 bg-white/[0.02] hover:bg-white/[0.04] transition-all duration-300">
        <div className="flex items-center gap-3">
          <div
            className={`w-10 h-10 rounded-lg bg-gradient-to-br ${tech.color} p-2.5 flex items-center justify-center`}
          >
            <Icon className="w-full h-full text-white" />
          </div>
          <div className="text-left">
            <div className="text-sm font-semibold text-white/90">
              {tech.label}
            </div>
            <div className="text-xs text-gray-600">{tech.desc}</div>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

const partnerNames = [
  'Ferrari',
  'Porsche',
  'McLaren',
  'Mercedes-AMG',
  'Red Bull Racing',
  'BMW M',
  'Audi Sport',
  'Toyota Gazoo',
]

function PartnerLogo({ name, index }: { name: string; index: number }) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      whileInView={{ opacity: 1 }}
      transition={{ delay: index * 0.05 }}
      viewport={{ once: true }}
      className="flex items-center justify-center px-6 py-4 rounded-lg border border-white/[0.02] bg-white/[0.01]"
    >
      <span className="text-sm font-bold tracking-widest text-gray-600 uppercase">
        {name}
      </span>
    </motion.div>
  )
}

export default function TechShowcaseSection() {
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
            Powered by{' '}
            <span className="bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              Enterprise Tech
            </span>
          </h2>
          <p className="text-gray-500 text-lg max-w-2xl mx-auto">
            Built on battle-tested infrastructure that scales to millions
          </p>
        </motion.div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-20">
          {techs.map((tech, index) => (
            <TechBadge key={index} tech={tech} index={index} />
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          viewport={{ once: true }}
        >
          <h3 className="text-center text-xs font-mono tracking-widest text-gray-600 uppercase mb-8">
            Trusted by Industry Leaders
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {partnerNames.map((name, index) => (
              <PartnerLogo key={index} name={name} index={index} />
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  )
}
