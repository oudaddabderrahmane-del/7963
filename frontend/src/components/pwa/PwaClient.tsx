'use client'

import { useEffect } from 'react'
import { registerServiceWorker } from '@/lib/pwa/register-sw'
import SplashScreen from '@/components/pwa/SplashScreen'
import InstallPrompt from '@/components/pwa/InstallPrompt'
import OnlineIndicator from '@/components/pwa/OnlineIndicator'

export default function PwaClient() {
  useEffect(() => {
    registerServiceWorker()
  }, [])

  return (
    <>
      <SplashScreen />
      <InstallPrompt />
      <OnlineIndicator />
    </>
  )
}
