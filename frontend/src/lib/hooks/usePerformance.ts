'use client'

import { useEffect, useRef } from 'react'

export function useRenderTiming(name: string) {
  const startRef = useRef(performance.now())

  useEffect(() => {
    const elapsed = performance.now() - startRef.current
    if (process.env.NODE_ENV === 'development' && elapsed > 16) {
      console.warn(`[perf] ${name} took ${elapsed.toFixed(1)}ms to render (target: <16ms)`)
    }
  })
}

export function useInteractionTiming() {
  const timings = useRef<Record<string, number[]>>({})

  const measure = (name: string) => {
    const start = performance.now()
    return () => {
      const elapsed = performance.now() - start
      if (!timings.current[name]) timings.current[name] = []
      timings.current[name].push(elapsed)
      if (process.env.NODE_ENV === 'development' && elapsed > 100) {
        console.warn(`[perf] ${name} took ${elapsed.toFixed(1)}ms (target: <100ms)`)
      }
    }
  }

  const report = () => {
    const entries = Object.entries(timings.current).map(([name, vals]) => ({
      name,
      count: vals.length,
      avg: vals.reduce((a, b) => a + b, 0) / vals.length,
      max: Math.max(...vals),
      min: Math.min(...vals),
      p95: vals.sort((a, b) => a - b)[Math.floor(vals.length * 0.95)],
    }))
    return entries
  }

  const clear = () => { timings.current = {} }

  return { measure, report, clear }
}

export function useFrameBudget(target = 16) {
  const frameCount = useRef(0)
  const lastFrameTime = useRef(performance.now())
  const fps = useRef(60)

  useEffect(() => {
    let running = true
    const check = () => {
      if (!running) return
      frameCount.current++
      const now = performance.now()
      const delta = now - lastFrameTime.current
      if (delta >= 1000) {
        fps.current = Math.round((frameCount.current * 1000) / delta)
        if (process.env.NODE_ENV === 'development' && fps.current < target) {
          console.warn(`[perf] ${fps.current} FPS (target: ${target})`)
        }
        frameCount.current = 0
        lastFrameTime.current = now
      }
      requestAnimationFrame(check)
    }
    const raf = requestAnimationFrame(check)
    return () => { running = false; cancelAnimationFrame(raf) }
  }, [target])

  return { fps: fps.current }
}
