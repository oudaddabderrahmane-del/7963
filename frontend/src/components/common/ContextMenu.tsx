'use client'

import { useEffect, useRef, useState } from 'react'

interface ContextMenuItem {
  label: string
  icon?: string
  danger?: boolean
  onClick: () => void
}

interface ContextMenuProps {
  items: ContextMenuItem[]
  children: React.ReactNode
}

export default function ContextMenu({ items, children }: ContextMenuProps) {
  const [open, setOpen] = useState(false)
  const [pos, setPos] = useState({ x: 0, y: 0 })
  const menuRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
    const close = () => setOpen(false)
    document.addEventListener('click', close)
    return () => document.removeEventListener('click', close)
  }, [open])

  const handleContext = (e: React.MouseEvent) => {
    e.preventDefault()
    setPos({ x: e.clientX, y: e.clientY })
    setOpen(true)
  }

  return (
    <div onContextMenu={handleContext}>
      {children}
      {open && (
        <div
          ref={menuRef}
          className="fixed z-[100] py-1 rounded-xl shadow-2xl min-w-[160px]"
          style={{
            left: pos.x,
            top: pos.y,
            backgroundColor: '#111111',
            border: '1px solid rgba(255,255,255,0.08)',
          }}
        >
          {items.map((item, i) => (
            <button
              key={i}
              onClick={() => { item.onClick(); setOpen(false) }}
              className="w-full flex items-center gap-2 px-3 py-2 text-xs text-left transition-all"
              style={{ color: item.danger ? '#ef4444' : '#8F8F8F' }}
              onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; if (!item.danger) e.currentTarget.style.color = '#EAEAEA' }}
              onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = item.danger ? '#ef4444' : '#8F8F8F' }}
            >
              {item.icon && <span className="text-sm">{item.icon}</span>}
              {item.label}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
