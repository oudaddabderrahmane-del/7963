'use client'

import { useRef, useState, useEffect, useCallback, ReactNode } from 'react'

interface VirtualListProps<T> {
  items: T[]
  renderItem: (item: T, index: number) => ReactNode
  overscan?: number
  itemHeight?: number
  className?: string
  emptyState?: ReactNode
  loadingState?: ReactNode
}

export default function VirtualList<T>({
  items,
  renderItem,
  overscan = 5,
  itemHeight = 80,
  className = '',
  emptyState,
  loadingState,
}: VirtualListProps<T>) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [viewport, setViewport] = useState({ start: 0, end: 10 })
  const [containerHeight, setContainerHeight] = useState(600)

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    const observer = new ResizeObserver(([entry]) => {
      setContainerHeight(entry.contentRect.height)
    })
    observer.observe(el)
    return () => observer.disconnect()
  }, [])

  const updateViewport = useCallback(() => {
    const el = containerRef.current
    if (!el) return
    const scrollTop = el.scrollTop
    const visibleCount = Math.ceil(containerHeight / itemHeight)
    const start = Math.max(0, Math.floor(scrollTop / itemHeight) - overscan)
    const end = Math.min(items.length, Math.ceil((scrollTop + containerHeight) / itemHeight) + overscan)
    setViewport({ start, end })
  }, [containerHeight, itemHeight, items.length, overscan])

  useEffect(() => {
    updateViewport()
  }, [items.length, containerHeight, updateViewport])

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    el.addEventListener('scroll', updateViewport, { passive: true })
    return () => el.removeEventListener('scroll', updateViewport)
  }, [updateViewport])

  if (loadingState && items.length === 0) return <>{loadingState}</>
  if (emptyState && items.length === 0) return <>{emptyState}</>

  const totalHeight = items.length * itemHeight
  const visibleItems = items.slice(viewport.start, viewport.end)

  return (
    <div
      ref={containerRef}
      className={`overflow-y-auto ${className}`}
      style={{ scrollbarWidth: 'thin' }}
      onScroll={updateViewport}
    >
      <div style={{ height: totalHeight, position: 'relative' }}>
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            transform: `translateY(${viewport.start * itemHeight}px)`,
          }}
        >
          {visibleItems.map((item, i) => (
            <div key={i} style={{ height: itemHeight }}>
              {renderItem(item, viewport.start + i)}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
