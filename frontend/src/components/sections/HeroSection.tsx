'use client'

import { useEffect, useRef, useState } from 'react'
import { motion, useScroll, useTransform, AnimatePresence } from 'framer-motion'
import Link from 'next/link'
import { ArrowRight, Sparkles, Play, ChevronDown } from 'lucide-react'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.2,
      delayChildren: 0.3,
    },
  },
}

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.8, ease: [0.25, 0.46, 0.45, 0.94] },
  },
}

const letterVariants = {
  hidden: { opacity: 0, y: 50, rotateX: -90 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    rotateX: 0,
    transition: {
      delay: i * 0.05,
      duration: 0.6,
      ease: [0.25, 0.46, 0.45, 0.94],
    },
  }),
}

const glowPulse = {
  initial: { opacity: 0.4, scale: 0.8 },
  animate: {
    opacity: [0.4, 0.8, 0.4],
    scale: [0.8, 1.1, 0.8],
    transition: {
      duration: 3,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
}

export default function HeroSection() {
  const sectionRef = useRef<HTMLElement>(null)
  const { scrollYProgress } = useScroll({
    target: sectionRef,
    offset: ['start start', 'end start'],
  })

  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0])
  const scale = useTransform(scrollYProgress, [0, 0.8], [1, 0.8])
  const y = useTransform(scrollYProgress, [0, 0.8], [0, -100])

  const title = '7963'
  const subtitle = "The Future Of Motion."
  const description =
    'A global platform for motorsport, engineering, AI, sim racing, vehicles, creators, and performance culture.'

  return (
    <motion.section
      ref={sectionRef}
      style={{ opacity, scale }}
      className="relative min-h-screen flex items-center justify-center overflow-hidden"
    >
      <div className="relative z-10 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-32">
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col items-center text-center"
        >
          <motion.div variants={itemVariants} className="mb-6">
            <motion.span
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-cyan-500/20 bg-cyan-500/5 text-cyan-400 text-sm font-mono tracking-wider"
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2, duration: 0.6 }}
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>v3.0.0 — ENTER THE FUTURE</span>
              <motion.span
                className="w-1.5 h-1.5 rounded-full bg-cyan-400"
                animate={{ opacity: [1, 0.2, 1] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              />
            </motion.span>
          </motion.div>

          <motion.h1
            variants={itemVariants}
            className="relative mb-4"
          >
            <div className="relative">
              <motion.span
                className="absolute -inset-x-20 -inset-y-10 bg-gradient-radial from-cyan-500/10 via-transparent to-transparent blur-3xl"
                variants={glowPulse}
                initial="initial"
                animate="animate"
              />
              <span className="relative flex flex-wrap justify-center gap-x-4 sm:gap-x-8">
                {title.split('').map((char, i) => (
                  <motion.span
                    key={i}
                    custom={i}
                    variants={letterVariants}
                    className="inline-block text-[clamp(4rem,15vw,10rem)] font-black leading-none tracking-[-0.03em]"
                    style={{
                      color: '#00f5ff',
                      textShadow:
                        '0 0 40px rgba(0,245,255,0.3), 0 0 80px rgba(0,245,255,0.1), 0 0 120px rgba(0,245,255,0.05)',
                      WebkitTextStroke: '1px rgba(0,245,255,0.3)',
                    }}
                  >
                    {char === ' ' ? '\u00A0' : char}
                  </motion.span>
                ))}
              </span>
            </div>
          </motion.h1>

          <motion.p
            variants={itemVariants}
            className="text-[clamp(1.2rem,3vw,2.5rem)] font-light tracking-[0.2em] uppercase mb-6"
            style={{
              color: '#94a3b8',
              textShadow: '0 0 30px rgba(0,245,255,0.1)',
            }}
          >
            <motion.span
              className="inline-block"
              animate={{
                textShadow: [
                  '0 0 20px rgba(0,245,255,0.1)',
                  '0 0 40px rgba(0,245,255,0.2)',
                  '0 0 20px rgba(0,245,255,0.1)',
                ],
              }}
              transition={{ duration: 3, repeat: Infinity }}
            >
              {subtitle}
            </motion.span>
          </motion.p>

          <motion.p
            variants={itemVariants}
            className="max-w-2xl text-base sm:text-lg text-gray-500 mb-12 leading-relaxed font-light"
          >
            {description}
          </motion.p>

          <motion.div
            variants={itemVariants}
            className="flex flex-col sm:flex-row gap-4 mb-16"
          >
            <Link href="/dashboard">
              <motion.span
                className="group relative inline-flex items-center gap-3 px-8 py-4 overflow-hidden rounded-lg font-semibold text-sm tracking-wider uppercase"
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.98 }}
              >
                <span className="absolute inset-0 bg-gradient-to-r from-cyan-500 to-blue-600" />
                <span className="absolute inset-0 bg-gradient-to-r from-cyan-400 to-blue-500 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                <span className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                  <span className="absolute inset-0 bg-[linear-gradient(45deg,transparent_25%,rgba(255,255,255,0.1)_50%,transparent_75%)] animate-shimmer" />
                </span>
                <span className="relative flex items-center gap-2 text-black">
                  Explore Platform
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </span>
              </motion.span>
            </Link>

            <Link href="/vehicles">
              <motion.span
                className="group relative inline-flex items-center gap-3 px-8 py-4 overflow-hidden rounded-lg font-semibold text-sm tracking-wider uppercase border border-white/10"
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.98 }}
              >
                <span className="absolute inset-0 bg-white/5 group-hover:bg-white/10 transition-colors" />
                <span className="relative flex items-center gap-2 text-white/90 group-hover:text-white">
                  <Play className="w-4 h-4" />
                  Enter Universe
                </span>
              </motion.span>
            </Link>
          </motion.div>

          <motion.div
            variants={itemVariants}
            className="flex items-center gap-8 text-xs text-gray-600 font-mono"
          >
            <div className="flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
              <span>2.4M+ Active Users</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
              <span>50K+ Vehicles</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse" />
              <span>AI-Powered</span>
            </div>
          </motion.div>
        </motion.div>
      </div>

      <motion.div
        className="absolute bottom-8 left-1/2 -translate-x-1/2"
        animate={{ y: [0, 8, 0] }}
        transition={{ duration: 2, repeat: Infinity }}
      >
        <ChevronDown className="w-6 h-6 text-gray-500" />
      </motion.div>
    </motion.section>
  )
}
