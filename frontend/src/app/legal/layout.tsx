import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Legal - 7963',
}

export default function LegalLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>
}
