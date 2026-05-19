'use client'

export function Loader({ className }: { className?: string }) {
  return (
    <div className={`relative w-20 h-20 flex items-center justify-center ${className || ''}`} style={{ filter: 'drop-shadow(0 0 2px #fff)' }}>
      {[10, 12, 14, 16, 18].map((w, i) => (
        <div
          key={i}
          className="absolute"
          style={{
            width: `${w}%`,
            aspectRatio: '1',
            backgroundColor: '#fef3fc',
            clipPath: 'polygon(50% 0%, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%)',
            animation: 'spin 6s linear infinite',
            animationDelay: `${i * 0.5}s`,
            opacity: 1 - i * 0.08,
          }}
        />
      ))}
    </div>
  )
}

export function AnimatedLoader({
  size = 'md',
  text = 'Loading',
  className,
}: {
  size?: 'sm' | 'md' | 'lg' | 'xl'
  text?: string
  className?: string
}) {
  const dimensions = { sm: 'w-16 h-16', md: 'w-24 h-24', lg: 'w-32 h-32', xl: 'w-40 h-40' }
  const innerSizes = { sm: [7, 9, 10, 12, 14], md: [10, 12, 14, 16, 18], lg: [14, 17, 20, 22, 25], xl: [18, 21, 25, 28, 32] }

  return (
    <div className={`flex flex-col items-center justify-center gap-6 ${className || ''}`}>
      <div className={`relative ${dimensions[size]} flex items-center justify-center`} style={{ filter: 'drop-shadow(0 0 4px rgba(0,212,255,0.3))' }}>
        {innerSizes[size].map((w, i) => (
          <div
            key={i}
            className="absolute"
            style={{
              width: `${w}%`,
              aspectRatio: '1',
              background: i === 0
                ? 'linear-gradient(135deg, #00d4ff, #ff0040, #00ffe1)'
                : i < 2
                  ? 'rgba(0,212,255,0.4)'
                  : 'rgba(255,255,255,0.1)',
              clipPath: 'polygon(50% 0%, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%)',
              animation: 'spin 6s linear infinite',
              animationDelay: `${i * 0.5}s`,
              opacity: 1 - i * 0.1,
            }}
          />
        ))}
        <div
          className="absolute z-10 rounded-full"
          style={{
            width: `${innerSizes[size][0] * 0.35}%`,
            aspectRatio: '1',
            background: '#080810',
            boxShadow: '0 0 10px rgba(0,212,255,0.5)',
          }}
        />
      </div>
      <div className="flex flex-col items-center gap-2">
        <span className="text-2xl font-black tracking-tighter">
          <span className="text-gradient">7963</span>
        </span>
        <span className="text-[10px] uppercase tracking-[0.3em] text-white/30 animate-pulse">{text}</span>
      </div>
      <div className="w-32 h-[2px] bg-white/5 rounded-full overflow-hidden">
        <div className="h-full w-1/3 bg-gradient-to-r from-electric-blue-400 via-crimson-400 to-cyan-400 rounded-full animate-[shimmer_1.5s_ease-in-out_infinite]" />
      </div>
    </div>
  )
}

export function PageLoader() {
  return (
    <div className="fixed inset-0 z-[9999] bg-[#080810] flex items-center justify-center">
      <div className="scanline" />
      <div className="holographic-overlay" />
      <AnimatedLoader size="xl" text="Initializing" />
    </div>
  )
}
