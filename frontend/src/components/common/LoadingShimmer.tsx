'use client'

interface LoadingShimmerProps {
  count?: number
  height?: number
  width?: string
  rounded?: string
  className?: string
}

export default function LoadingShimmer({
  count = 3,
  height = 12,
  width = '100%',
  rounded = 'lg',
  className = '',
}: LoadingShimmerProps) {
  return (
    <div className={`space-y-3 ${className}`}>
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className="animate-pulse"
          style={{
            height,
            width: typeof width === 'string' && width.includes('%') ? width : width,
            borderRadius: 8,
            backgroundColor: 'rgba(255,255,255,0.04)',
          }}
        >
          <div
            className="w-full h-full"
            style={{
              borderRadius: 8,
              background: 'linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.03) 50%, transparent 100%)',
              backgroundSize: '200% 100%',
              animation: 'shimmer 1.5s ease-in-out infinite',
            }}
          />
        </div>
      ))}
      <style>{`
        @keyframes shimmer {
          0% { background-position: 200% 0; }
          100% { background-position: -200% 0; }
        }
      `}</style>
    </div>
  )
}

export function CardShimmer() {
  return (
    <div
      className="overflow-hidden animate-pulse rounded-2xl"
      style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
    >
      <div style={{ height: 160, backgroundColor: 'rgba(255,255,255,0.03)' }} />
      <div className="p-4 space-y-3">
        <div style={{ height: 14, width: '70%', borderRadius: 4, backgroundColor: 'rgba(255,255,255,0.04)' }} />
        <div style={{ height: 10, width: '50%', borderRadius: 4, backgroundColor: 'rgba(255,255,255,0.03)' }} />
        <div style={{ height: 10, width: '30%', borderRadius: 4, backgroundColor: 'rgba(255,255,255,0.03)' }} />
      </div>
    </div>
  )
}
