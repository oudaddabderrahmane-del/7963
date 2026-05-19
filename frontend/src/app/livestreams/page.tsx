/**
 * Livestreams page
 */
'use client'

import { motion } from 'framer-motion'
import { Play, Users } from 'lucide-react'

export default function LivestreamsPage() {
  return (
    <div className="min-h-screen py-12">
      <div className="container-custom px-4">
        <h1 className="text-4xl font-bold mb-4">Livestreams</h1>
        <p className="text-dark-400 mb-8">Watch live races and events in real-time</p>

        {/* Featured Livestream */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12 relative"
        >
          <div className="aspect-video bg-dark-800 rounded-lg overflow-hidden relative">
            <div className="w-full h-full flex items-center justify-center">
              <Play className="w-16 h-16 text-cyberpunk-cyan/50" />
            </div>
            <div className="absolute top-4 right-4 bg-red-600 px-3 py-1 rounded-full flex items-center gap-2 text-sm">
              <div className="w-2 h-2 rounded-full bg-white animate-pulse"></div>
              LIVE
            </div>
          </div>
          <h2 className="text-2xl font-bold mt-4 mb-2">Featured Event</h2>
          <div className="flex items-center gap-2 text-dark-400">
            <Users className="w-5 h-5" />
            <span>5,234 viewers</span>
          </div>
        </motion.div>

        {/* Active Livestreams */}
        <div className="mb-12">
          <h3 className="text-2xl font-bold mb-6">Active Now</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="card group cursor-pointer"
              >
                <div className="relative aspect-video bg-dark-800 rounded-lg mb-4 group-hover:border-cyberpunk-cyan/50 transition-smooth">
                  <div className="absolute top-2 right-2 bg-red-600 px-2 py-1 rounded text-xs">LIVE</div>
                </div>
                <h4 className="font-semibold mb-2">Stream Title</h4>
                <div className="flex items-center gap-2 text-dark-400 text-sm">
                  <Users className="w-4 h-4" />
                  <span>1,234 viewers</span>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Past Broadcasts */}
        <div>
          <h3 className="text-2xl font-bold mb-6">Past Broadcasts</h3>
          <div className="card">
            <div className="space-y-4">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="flex items-center gap-4 pb-4 border-b border-dark-700 last:border-0 group cursor-pointer">
                  <div className="w-20 h-20 bg-dark-800 rounded group-hover:border-cyberpunk-cyan/50 transition-smooth">
                    <div className="w-full h-full flex items-center justify-center">
                      <Play className="w-8 h-8 text-dark-600" />
                    </div>
                  </div>
                  <div className="flex-1">
                    <p className="font-semibold group-hover:text-cyberpunk-cyan">Broadcast Title</p>
                    <p className="text-dark-400 text-sm">Streamed 3 days ago</p>
                  </div>
                  <div className="text-right">
                    <p className="text-dark-400 text-sm">2:45:30</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
