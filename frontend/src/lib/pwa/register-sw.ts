export function registerServiceWorker() {
  if (typeof window === 'undefined') return
  if (!('serviceWorker' in navigator)) return
  if (process.env.NODE_ENV !== 'production') return

  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').then((reg) => {
      reg.addEventListener('updatefound', () => {
        const installing = reg.installing
        if (!installing) return
        installing.addEventListener('statechange', () => {
          if (installing.state === 'installed' && navigator.serviceWorker.controller) {
            dispatchEvent(new CustomEvent('sw-update', { detail: reg }))
          }
        })
      })
    }).catch(() => {})
  })
}

export async function checkForSWUpdate() {
  if (!('serviceWorker' in navigator)) return null
  const reg = await navigator.serviceWorker.getRegistration()
  if (!reg) return null
  return reg.update()
}

export function getSWRegistration() {
  if (!('serviceWorker' in navigator)) return null
  return navigator.serviceWorker.getRegistration()
}
