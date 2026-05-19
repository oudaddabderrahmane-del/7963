import { clsx } from 'clsx'

const STAR_PATH = 'M 50 5 L 61 35 L 95 35 L 68 57 L 79 91 L 50 70 L 21 91 L 32 57 L 5 35 L 39 35 Z'

type LogoVariant = 'full' | 'navbar' | 'icon' | 'minimal' | 'loading' | 'favicon'
type LogoTheme = 'light' | 'dark' | 'neon'

interface LogoProps {
  variant?: LogoVariant
  theme?: LogoTheme
  size?: 'sm' | 'md' | 'lg' | 'xl'
  className?: string
}

const sizeMap = {
  sm: { outer: 28, inner: 20, text: 'text-sm' },
  md: { outer: 36, inner: 28, text: 'text-lg' },
  lg: { outer: 48, inner: 36, text: 'text-2xl' },
  xl: { outer: 64, inner: 48, text: 'text-3xl' },
}

function StarShape({ size = 'md', className }: { size?: 'sm' | 'md' | 'lg' | 'xl'; className?: string }) {
  const s = sizeMap[size]
  return (
    <svg width={s.outer} height={s.outer} viewBox="0 0 100 100" className={className}>
      <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" />
    </svg>
  )
}

function NeonStar({ size = 'md', className }: { size?: 'sm' | 'md' | 'lg' | 'xl'; className?: string }) {
  const s = sizeMap[size]
  return (
    <svg width={s.outer} height={s.outer} viewBox="0 0 100 100" className={className}>
      <defs>
        <linearGradient id="neonStarGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#00d4ff" />
          <stop offset="50%" stopColor="#0088ff" />
          <stop offset="100%" stopColor="#00ffe1" />
        </linearGradient>
        <filter id="neonGlow">
          <feDropShadow dx="0" dy="0" stdDeviation="4" floodColor="#00d4ff" floodOpacity="0.5" />
        </filter>
      </defs>
      <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="url(#neonStarGrad)" filter="url(#neonGlow)" />
    </svg>
  )
}

export function AnimatedLogo({ size = 'md', className }: { size?: 'sm' | 'md' | 'lg' | 'xl'; className?: string }) {
  const s = sizeMap[size]
  const sizes = [s.inner * 0.5, s.inner * 0.6, s.inner * 0.7, s.inner * 0.8, s.inner * 0.9]
  const delays = [0, 0.4, 0.8, 1.2, 1.6]

  return (
    <div className={clsx('relative flex items-center justify-center', className)} style={{ width: s.outer, height: s.outer }}>
      <svg width="0" height="0" className="absolute">
        <defs>
          <linearGradient id="animStarGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00d4ff" />
            <stop offset="50%" stopColor="#ffffff" />
            <stop offset="100%" stopColor="#00ffe1" />
          </linearGradient>
        </defs>
      </svg>
      {sizes.map((sz, i) => (
        <div
          key={i}
          className="absolute"
          style={{
            width: sz,
            height: sz,
            animation: `spin ${3 + i * 0.5}s linear infinite`,
            animationDelay: `${delays[i]}s`,
            opacity: 1 - i * 0.12,
            filter: i === 0 ? 'drop-shadow(0 0 6px rgba(0,212,255,0.6))' : 'none',
          }}
        >
          <svg width="100%" height="100%" viewBox="0 0 100 100">
            <polygon
              points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35"
              fill={i === 0 ? 'url(#animStarGrad)' : i < 2 ? 'rgba(0,212,255,0.5)' : 'rgba(255,255,255,0.15)'}
            />
          </svg>
        </div>
      ))}
      <svg width={sizes[0] * 0.45} height={sizes[0] * 0.45} viewBox="0 0 100 100" className="absolute z-10">
        <circle cx="50" cy="50" r="15" fill="#080810" />
        <circle cx="50" cy="50" r="10" fill="#00d4ff" opacity="0.6" className="animate-pulse" />
      </svg>
    </div>
  )
}

export function Logo({
  variant = 'full',
  theme = 'light',
  size = 'md',
  className,
}: LogoProps) {
  const s = sizeMap[size]

  if (variant === 'navbar') {
    const s = sizeMap[size]
    return (
      <div className={clsx('flex items-center gap-2 group shrink-0', className)}>
        <div className={clsx('relative', s.outer && `w-[${s.outer}px] h-[${s.outer}px]`)} style={{ width: s.outer, height: s.outer }}>
          <div className="absolute inset-0 bg-electric-blue-400/20 rounded-full blur-xl opacity-60 group-hover:opacity-100 transition-opacity animate-neon-pulse" />
          <svg viewBox="0 0 100 100" className="w-full h-full relative drop-shadow-[0_0_8px_rgba(0,212,255,0.3)]">
            <defs>
              <linearGradient id="navStarGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#00d4ff" />
                <stop offset="50%" stopColor="#ff0040" />
                <stop offset="100%" stopColor="#00ffe1" />
              </linearGradient>
            </defs>
            <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="url(#navStarGrad)" className="animate-spin-slow" style={{ animationDuration: '20s', transformOrigin: 'center' }} />
            <polygon points="50,15 57,33 76,33 61,45 67,65 50,52 33,65 39,45 24,33 43,33" fill="#080810" opacity="0.6" />
          </svg>
        </div>
        <span className={clsx('font-black tracking-tighter', s.text)}>
          <span className="text-gradient">7963</span>
        </span>
      </div>
    )
  }

  if (variant === 'icon') {
    return (
      <NeonStar size={size} className={className} />
    )
  }

  if (variant === 'minimal') {
    return (
      <StarShape size={size} className={clsx('opacity-80', className)} />
    )
  }

  if (variant === 'favicon') {
    return (
      <svg width="32" height="32" viewBox="0 0 100 100" className={className}>
        <defs>
          <linearGradient id="favGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00d4ff" />
            <stop offset="100%" stopColor="#0088ff" />
          </linearGradient>
        </defs>
        <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="url(#favGrad)" />
      </svg>
    )
  }

  if (variant === 'loading') {
    return (
      <div className={clsx('flex flex-col items-center justify-center gap-4', className)}>
        <AnimatedLogo size="xl" />
        <div className="flex flex-col items-center gap-1">
          <span className="text-3xl font-black tracking-tighter">
            <span className="text-gradient">7963</span>
          </span>
          <span className="text-[10px] uppercase tracking-[0.25em] text-white/30 animate-pulse">The Future Of Motion</span>
        </div>
        <div className="w-32 h-[2px] bg-white/5 rounded-full overflow-hidden mt-2">
          <div className="h-full w-1/2 bg-gradient-to-r from-electric-blue-400 via-crimson-400 to-cyan-400 rounded-full animate-[shimmer_1.5s_ease-in-out_infinite]" />
        </div>
      </div>
    )
  }

  return (
    <div className={clsx('flex items-center gap-2', className)}>
      <NeonStar size={size} />
      <div className="flex flex-col leading-none">
        <span className={clsx('font-black tracking-tighter', s.text)}>
          <span className="text-gradient">7963</span>
        </span>
        <span className="text-[8px] uppercase tracking-[0.25em] text-white/30 font-light">The Future Of Motion</span>
      </div>
    </div>
  )
}

export function LogoLoading() {
  return <Logo variant="loading" />
}

export function LogoIcon({ size = 'md', className }: { size?: 'sm' | 'md' | 'lg' | 'xl'; className?: string }) {
  return <Logo variant="icon" size={size} className={className} />
}
