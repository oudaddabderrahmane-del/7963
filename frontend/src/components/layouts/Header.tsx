/**
 * Header component
 */
'use client'

import React, { useState } from 'react'
import Link from 'next/link'
import { useUser } from '@hooks/index'

export function Header() {
  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const { user, isAuthenticated } = useUser()

  return (
    <header className="sticky top-0 z-50 glass-dark border-b border-dark-700">
      <nav className="container-custom px-4 py-4 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 cyber-text text-2xl font-bold">
          ⚡ 7963
        </Link>

        {/* Desktop Navigation */}
        <ul className="hidden md:flex items-center gap-8">
          <li><Link href="/vehicles" className="hover:text-cyberpunk-cyan transition-smooth">Vehicles</Link></li>
          <li><Link href="/motorsport" className="hover:text-cyberpunk-cyan transition-smooth">Motorsport</Link></li>
          <li><Link href="/livestreams" className="hover:text-cyberpunk-cyan transition-smooth">Live</Link></li>
          <li><Link href="/engineering" className="hover:text-cyberpunk-cyan transition-smooth">Engineering</Link></li>
        </ul>

        {/* Auth Links */}
        <div className="flex items-center gap-4">
          {isAuthenticated ? (
            <>
              <Link href="/dashboard" className="btn-secondary text-sm">Dashboard</Link>
              <Link href="/profile" className="btn-primary text-sm">Profile</Link>
            </>
          ) : (
            <>
              <Link href="/auth/login" className="btn-secondary text-sm">Login</Link>
              <Link href="/auth/register" className="btn-primary text-sm">Sign Up</Link>
            </>
          )}

          {/* Mobile Menu Button */}
          <button 
            className="md:hidden p-2 text-2xl"
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            aria-label="Toggle menu"
          >
            {isMenuOpen ? '✕' : '☰'}
          </button>
        </div>

        {/* Mobile Navigation */}
        {isMenuOpen && (
          <div className="absolute top-full left-0 right-0 glass-dark border-b border-dark-700 md:hidden p-4">
            <ul className="flex flex-col gap-4">
              <li><Link href="/vehicles" className="block hover:text-cyberpunk-cyan">Vehicles</Link></li>
              <li><Link href="/motorsport" className="block hover:text-cyberpunk-cyan">Motorsport</Link></li>
              <li><Link href="/livestreams" className="block hover:text-cyberpunk-cyan">Live</Link></li>
              <li><Link href="/engineering" className="block hover:text-cyberpunk-cyan">Engineering</Link></li>
            </ul>
          </div>
        )}
      </nav>
    </header>
  )
}
