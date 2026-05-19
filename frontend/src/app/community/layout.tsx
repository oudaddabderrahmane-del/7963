import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Communities - 7963',
}

export default function CommunityLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>
}
