'use client'

import { AnimatedLoader } from '@/components/ui/Loader'

export default function LoadingPage() {
  return (
    <div className="fixed inset-0 z-[9999] bg-[#080810] flex items-center justify-center">
      <div className="scanline" />
      <div className="holographic-overlay" />
      <AnimatedLoader size="xl" text="Initializing" />
    </div>
  )
}
