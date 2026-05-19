'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'

interface LogoProps {
  size?: 'sm' | 'md' | 'lg' | 'xl'
  animated?: boolean
  withText?: boolean
  href?: string
  glow?: boolean
}

const sizes = {
  sm: { icon: 28, text: 'text-lg', spacing: 2 },
  md: { icon: 36, text: 'text-xl', spacing: 2.5 },
  lg: { icon: 48, text: 'text-2xl', spacing: 3 },
  xl: { icon: 64, text: 'text-4xl', spacing: 4 },
}

export function Logo({ size = 'md', animated = true, withText = true, href, glow = true }: LogoProps) {
  const s = sizes[size]
  const content = (
    <div className="flex items-center gap-2 group">
      <div className="relative" style={{ width: s.icon, height: s.icon }}>
        <svg
          width={s.icon}
          height={s.icon}
          viewBox="0 0 100 100"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="relative z-10"
        >
          <defs />

          {/* Outer ring - mechanical */}
          <circle cx="50" cy="50" r="46" stroke="white" strokeWidth="1.5" opacity="0.5" />
          <circle cx="50" cy="50" r="42" stroke="white" strokeWidth="0.5" opacity="0.3" strokeDasharray="4 4" />

          {/* Star core - 4-pointed mechanical star */}
          <path
            d="M50 8 L54 38 L84 42 L54 46 L50 76 L46 46 L16 42 L46 38 Z"
            fill="white"
          />

          {/* Inner diamond */}
          <path
            d="M50 24 L60 42 L50 60 L40 42 Z"
            fill="white"
            opacity="0.3"
          />

          {/* Center dot */}
          <circle cx="50" cy="42" r="4" fill="white" opacity="0.8" />

          {/* Energy lines */}
          <line x1="50" y1="8" x2="50" y2="38" stroke="white" strokeWidth="0.5" opacity="0.4" />
          <line x1="50" y1="46" x2="50" y2="76" stroke="white" strokeWidth="0.5" opacity="0.4" />
          <line x1="16" y1="42" x2="46" y2="42" stroke="white" strokeWidth="0.5" opacity="0.4" />
          <line x1="54" y1="42" x2="84" y2="42" stroke="white" strokeWidth="0.5" opacity="0.4" />

          {/* Outer tech dots */}
          {[0, 45, 90, 135, 180, 225, 270, 315].map((angle) => {
            const rad = (angle * Math.PI) / 180
            const cx = 50 + 38 * Math.cos(rad)
            const cy = 42 + 38 * Math.sin(rad)
            return (
              <circle key={angle} cx={cx} cy={cy} r="2" fill="white" opacity="0.6" />
            )
          })}
        </svg>

        {animated && (
          <motion.div
            className="absolute inset-0 rounded-full"
            animate={{
              boxShadow: [
                '0 0 10px rgba(255,255,255,0.3), 0 0 20px rgba(255,255,255,0.1)',
                '0 0 20px rgba(255,255,255,0.5), 0 0 40px rgba(255,255,255,0.2)',
                '0 0 10px rgba(255,255,255,0.3), 0 0 20px rgba(255,255,255,0.1)',
              ],
            }}
            transition={{ duration: 3, repeat: Infinity }}
          />
        )}

        {animated && (
          <motion.div
            className="absolute inset-0"
            animate={{ rotate: 360 }}
            transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
          >
            <svg width={s.icon} height={s.icon} viewBox="0 0 100 100" className="absolute inset-0">
              <circle
                cx="50" cy="42" r="30"
                fill="none" stroke="white"
                strokeWidth="0.5" opacity="0.15"
                strokeDasharray="2 6"
              />
            </svg>
          </motion.div>
        )}
      </div>

      {withText && (
        <div className={`font-bold tracking-tight ${s.text}`}>
          <span className="text-white">
            7963
          </span>
        </div>
      )}
    </div>
  )

  if (href) {
    return <Link href={href}>{content}</Link>
  }
  return content
}

export function LogoIcon({ size = 36, animated = true }: { size?: number; animated?: boolean }) {
  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="relative z-10"
      >
        <circle cx="50" cy="50" r="46" stroke="white" strokeWidth="1" opacity="0.4" />
        <path
          d="M50 8 L54 38 L84 42 L54 46 L50 76 L46 46 L16 42 L46 38 Z"
          fill="white"
        />
        <path d="M50 24 L60 42 L50 60 L40 42 Z" fill="white" opacity="0.3" />
        <circle cx="50" cy="42" r="4" fill="white" opacity="0.8" />
      </svg>
      {animated && (
        <motion.div
          className="absolute inset-0"
          animate={{ rotate: 360 }}
          transition={{ duration: 15, repeat: Infinity, ease: 'linear' }}
        >
          <svg width={size} height={size} viewBox="0 0 100 100">
            <circle
              cx="50" cy="42" r="30"
              fill="none"
              stroke="white"
              strokeWidth="0.5"
              opacity="0.15"
              strokeDasharray="2 6"
            />
          </svg>
        </motion.div>
      )}
    </div>
  )
}
