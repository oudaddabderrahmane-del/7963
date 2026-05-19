/**
 * Footer component
 */
import React from 'react'

export function Footer() {
  return (
    <footer className="glass-dark border-t border-dark-700 mt-24">
      <div className="container-custom px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">
          {/* Company */}
          <div>
            <h3 className="cyber-text mb-4">7963</h3>
            <p className="text-dark-400 text-sm">Futuristic motorsport, transport, engineering, and social media platform.</p>
          </div>

          {/* Product */}
          <div>
            <h4 className="font-semibold mb-4">Product</h4>
            <ul className="space-y-2 text-sm text-dark-400">
              <li><a href="/vehicles" className="hover:text-cyberpunk-cyan transition">Vehicles</a></li>
              <li><a href="/motorsport" className="hover:text-cyberpunk-cyan transition">Motorsport</a></li>
              <li><a href="/livestreams" className="hover:text-cyberpunk-cyan transition">Livestreams</a></li>
              <li><a href="/shop" className="hover:text-cyberpunk-cyan transition">Shop</a></li>
            </ul>
          </div>

          {/* Developers */}
          <div>
            <h4 className="font-semibold mb-4">Developers</h4>
            <ul className="space-y-2 text-sm text-dark-400">
              <li><a href="/docs" className="hover:text-cyberpunk-cyan transition">Documentation</a></li>
              <li><a href="/api" className="hover:text-cyberpunk-cyan transition">API</a></li>
              <li><a href="/github" className="hover:text-cyberpunk-cyan transition">GitHub</a></li>
            </ul>
          </div>

          {/* Social */}
          <div>
            <h4 className="font-semibold mb-4">Follow</h4>
            <div className="flex gap-4">
              <a href="https://github.com" className="text-dark-400 hover:text-cyberpunk-cyan transition" title="GitHub" aria-label="GitHub">GitHub</a>
              <a href="https://twitter.com" className="text-dark-400 hover:text-cyberpunk-cyan transition" title="Twitter" aria-label="Twitter">Twitter</a>
              <a href="https://linkedin.com" className="text-dark-400 hover:text-cyberpunk-cyan transition" title="LinkedIn" aria-label="LinkedIn">LinkedIn</a>
              <a href="mailto:info@7963.com" className="text-dark-400 hover:text-cyberpunk-cyan transition" title="Email" aria-label="Email">Email</a>
            </div>
          </div>
        </div>

        <div className="border-t border-dark-700 pt-8 flex flex-col md:flex-row justify-between items-center text-sm text-dark-400">
          <p>&copy; 2026 7963 Platform. All rights reserved.</p>
          <ul className="flex gap-6 mt-4 md:mt-0">
            <li><a href="/privacy" className="hover:text-cyberpunk-cyan transition">Privacy</a></li>
            <li><a href="/terms" className="hover:text-cyberpunk-cyan transition">Terms</a></li>
            <li><a href="/contact" className="hover:text-cyberpunk-cyan transition">Contact</a></li>
          </ul>
        </div>
      </div>
    </footer>
  )
}
