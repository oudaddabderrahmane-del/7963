'use client'

import { useState, useCallback, useRef, useEffect } from 'react'

interface SheetItem {
  label: string
  icon?: string
  onClick: () => void
  danger?: boolean
}

interface ShareSheetProps {
  title?: string
  url?: string
  text?: string
  customItems?: SheetItem[]
}

export function useShareSheet() {
  const [show, setShow] = useState(false)
  const [config, setConfig] = useState<ShareSheetProps | null>(null)

  const open = useCallback((props: ShareSheetProps) => {
    setConfig(props)
    setShow(true)
  }, [])

  const close = useCallback(() => {
    setShow(false)
    setTimeout(() => setConfig(null), 200)
  }, [])

  return { show, config, open, close }
}

export default function ShareSheet({ title, url, text, customItems }: ShareSheetProps) {
  const [closing, setClosing] = useState(false)

  const handleClose = useCallback(() => {
    setClosing(true)
    setTimeout(() => {
      setClosing(false)
      const event = new CustomEvent('close-sheet')
      window.dispatchEvent(event)
    }, 200)
  }, [])

  const handleNativeShare = useCallback(async () => {
    if (navigator.share) {
      try {
        await navigator.share({ title, url, text })
        handleClose()
      } catch {}
    }
  }, [title, url, text, handleClose])

  const handleCopyLink = useCallback(() => {
    if (url) {
      navigator.clipboard.writeText(url)
      handleClose()
    }
  }, [url, handleClose])

  const defaultItems: SheetItem[] = [
    { label: 'Share via...', icon: '⊞', onClick: handleNativeShare },
    { label: 'Copy Link', icon: '⊡', onClick: handleCopyLink },
  ]

  const items = [...defaultItems, ...(customItems || [])]

  return (
    <div
      className={`fixed inset-0 z-50 flex items-end justify-center transition-opacity duration-200 ${
        closing ? 'opacity-0' : 'opacity-100'
      }`}
      style={{ backgroundColor: 'rgba(0,0,0,0.6)' }}
      onClick={handleClose}
    >
      <div
        className={`w-full max-w-lg bg-[#111111] rounded-t-2xl border-t border-white/10 p-5 transition-transform duration-200 ${
          closing ? 'translate-y-full' : 'translate-y-0'
        }`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="w-8 h-1 rounded-full bg-white/20 mx-auto mb-4" />

        {title && (
          <p className="text-sm font-medium text-[#EAEAEA] mb-1">{title}</p>
        )}
        {text && (
          <p className="text-xs text-[#8F8F8F] mb-4 line-clamp-2">{text}</p>
        )}

        <div className="space-y-1">
          {items.map((item) => (
            <button
              key={item.label}
              onClick={() => { item.onClick(); handleClose() }}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm transition-all ${
                item.danger
                  ? 'text-[#8F8F8F] hover:bg-white/5'
                  : 'text-[#EAEAEA] hover:bg-white/5'
              }`}
            >
              {item.icon && <span className="text-lg w-6 text-center">{item.icon}</span>}
              {item.label}
            </button>
          ))}
        </div>

        <button
          onClick={handleClose}
          className="w-full mt-3 py-3 rounded-xl text-sm font-medium text-[#8F8F8F] hover:bg-white/5 transition-colors"
        >
          Cancel
        </button>
      </div>
    </div>
  )
}

export function GlobalShareSheet() {
  const [props, setProps] = useState<ShareSheetProps | null>(null)
  const [visible, setVisible] = useState(false)
  const [closing, setClosing] = useState(false)

  useEffect(() => {
    const handler = (e: Event) => {
      const custom = e as CustomEvent<ShareSheetProps>
      setProps(custom.detail)
      setVisible(true)
      setClosing(false)
    }
    window.addEventListener('open-share-sheet', handler as any)
    window.addEventListener('close-sheet', () => {
      setClosing(true)
      setTimeout(() => { setVisible(false); setClosing(false) }, 200)
    })
    return () => {
      window.removeEventListener('open-share-sheet', handler as any)
      window.removeEventListener('close-sheet', () => {})
    }
  }, [])

  if (!visible || !props) return null

  return (
    <div
      className={`fixed inset-0 z-50 flex items-end justify-center transition-opacity duration-200 ${
        closing ? 'opacity-0' : 'opacity-100'
      }`}
      style={{ backgroundColor: 'rgba(0,0,0,0.6)' }}
      onClick={() => window.dispatchEvent(new CustomEvent('close-sheet'))}
    >
      <div
        className={`w-full max-w-lg bg-[#111111] rounded-t-2xl border-t border-white/10 p-5 transition-transform duration-200 ${
          closing ? 'translate-y-full' : 'translate-y-0'
        }`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="w-8 h-1 rounded-full bg-white/20 mx-auto mb-4" />
        {props.title && <p className="text-sm font-medium text-[#EAEAEA] mb-1">{props.title}</p>}
        {props.text && <p className="text-xs text-[#8F8F8F] mb-4 line-clamp-2">{props.text}</p>}
        <div className="space-y-1">
          <button
            onClick={() => { props.url && navigator.clipboard.writeText(props.url); window.dispatchEvent(new CustomEvent('close-sheet')) }}
            className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm text-[#EAEAEA] hover:bg-white/5 transition-colors"
          >
            <span className="text-lg w-6 text-center">⊡</span>
            Copy Link
          </button>
          {navigator.share && (
            <button
              onClick={() => { navigator.share({ title: props.title, url: props.url, text: props.text }); window.dispatchEvent(new CustomEvent('close-sheet')) }}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm text-[#EAEAEA] hover:bg-white/5 transition-colors"
            >
              <span className="text-lg w-6 text-center">⊞</span>
              Share via...
            </button>
          )}
        </div>
        <button
          onClick={() => window.dispatchEvent(new CustomEvent('close-sheet'))}
          className="w-full mt-3 py-3 rounded-xl text-sm font-medium text-[#8F8F8F] hover:bg-white/5 transition-colors"
        >
          Cancel
        </button>
      </div>
    </div>
  )
}

export function openShareSheet(props: ShareSheetProps) {
  const event = new CustomEvent('open-share-sheet', { detail: props })
  window.dispatchEvent(event)
}
