import type { Metadata, Viewport } from 'next'
import { Inter, JetBrains_Mono } from 'next/font/google'
import './globals.css'
import { AuthProvider } from '@/contexts/AuthContext'
import AppLayout from '@/components/layout/AppLayout'
import PwaClient from '@/components/pwa/PwaClient'

const inter = Inter({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-inter',
})

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-mono',
})

export const metadata: Metadata = {
  title: '7963 — The Future Of Motion',
  description: 'A next-generation platform connecting motorsport, engineering, AI, creators, sim racing, vehicles, and performance culture into one futuristic ecosystem.',
  keywords: ['motorsport', 'racing', 'telemetry', 'AI', 'sim racing', 'engineering', 'hypercar'],
  manifest: '/manifest.json',
  appleWebApp: {
    capable: true,
    statusBarStyle: 'black-translucent',
    title: '7963',
  },
  openGraph: {
    title: '7963 — The Future Of Motion',
    description: 'Next-generation motorsport and mobility platform',
    siteName: '7963',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: '7963 — The Future Of Motion',
    description: 'Next-generation motorsport and mobility platform',
  },
}

export const viewport: Viewport = {
  themeColor: '#090909',
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
  userScalable: false,
  viewportFit: 'cover',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <head>
        <link rel="apple-touch-icon" href="/apple-icon.svg" />
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
        <meta name="apple-mobile-web-app-title" content="7963" />
      </head>
      <body className="font-sans antialiased">
        <AuthProvider>
          <AppLayout>
            {children}
          </AppLayout>
        </AuthProvider>
        <PwaClient />
      </body>
    </html>
  )
}
