import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Friends - 7963',
}

export default function FriendsLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>
}
