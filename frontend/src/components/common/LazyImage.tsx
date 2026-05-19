'use client'

import { useState } from 'react'
import { useIntersectionObserver } from '@/lib/hooks/useIntersectionObserver'

interface LazyImageProps {
  src?: string
  alt: string
  className?: string
  fallback?: React.ReactNode
  width?: number
  height?: number
}

export default function LazyImage({ src, alt, className, fallback, width, height }: LazyImageProps) {
  const [loaded, setLoaded] = useState(false)
  const [error, setError] = useState(false)
  const { ref, isVisible } = useIntersectionObserver<HTMLDivElement>({ rootMargin: '200px' })

  if (!src || error) {
    return (
      <div ref={ref} className={className}>
        {fallback || (
          <div className="w-full h-full flex items-center justify-center" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="1.5">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <circle cx="8.5" cy="8.5" r="1.5" />
              <path d="M21 15l-5-5L5 21" />
            </svg>
          </div>
        )}
      </div>
    )
  }

  return (
    <div ref={ref} className={className} style={{ position: 'relative', overflow: 'hidden' }}>
      {!loaded && (
        <div className="absolute inset-0" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }}>
          <div
            className="w-full h-full"
            style={{
              background: 'linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.04) 50%, transparent 100%)',
              backgroundSize: '200% 100%',
              animation: 'shimmer 1.5s ease-in-out infinite',
            }}
          />
        </div>
      )}
      {isVisible && (
        <img
          src={src}
          alt={alt}
          width={width}
          height={height}
          loading="lazy"
          onLoad={() => setLoaded(true)}
          onError={() => setError(true)}
          className={`w-full h-full object-cover transition-opacity duration-300 ${loaded ? 'opacity-100' : 'opacity-0'}`}
        />
      )}
    </div>
  )
}
