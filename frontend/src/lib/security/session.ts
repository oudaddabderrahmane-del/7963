export interface SessionInfo {
  id: string
  device: string
  browser: string
  os: string
  ip: string
  location: string | null
  isCurrent: boolean
  lastActive: string
  createdAt: string
}

export interface LoginHistoryEntry {
  id: string
  ip: string
  device: string
  browser: string
  location: string | null
  success: boolean
  timestamp: string
}

export function getDeviceInfo(): { device: string; browser: string; os: string } {
  const ua = navigator.userAgent
  const osMap: Record<string, RegExp> = {
    Windows: /Windows NT/i,
    macOS: /Mac OS X/i,
    iOS: /iPhone|iPad|iPod/i,
    Android: /Android/i,
    Linux: /Linux/i,
  }
  const browserMap: Record<string, RegExp> = {
    Chrome: /Chrome/i,
    Firefox: /Firefox/i,
    Safari: /Safari/i,
    Edge: /Edg/i,
    Opera: /OPR/i,
  }
  const deviceMap: Record<string, RegExp> = {
    iPhone: /iPhone/i,
    iPad: /iPad/i,
    'Android Phone': /Android.*Mobile/i,
    'Android Tablet': /Android(?!.*Mobile)/i,
    Desktop: /Windows|Mac|Linux/i,
  }

  const os = Object.entries(osMap).find(([, p]) => p.test(ua))?.[0] || 'Unknown'
  const browser = Object.entries(browserMap).find(([, p]) => p.test(ua))?.[0] || 'Unknown'
  const device = Object.entries(deviceMap).find(([, p]) => p.test(ua))?.[0] || 'Desktop'

  return { device, browser, os }
}
