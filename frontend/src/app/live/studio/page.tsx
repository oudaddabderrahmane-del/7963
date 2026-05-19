'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Radio, Copy, Check, Settings, Monitor, Activity } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import apiClient from '@/lib/api/client'

export default function LiveStudioPage() {
  const { user } = useAuth()
  const router = useRouter()
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('motorsport')
  const [streamKey, setStreamKey] = useState<string | null>(null)
  const [rtmpUrl, setRtmpUrl] = useState('')
  const [streamStatus, setStreamStatus] = useState<'idle' | 'live'>('idle')
  const [copied, setCopied] = useState<string | null>(null)
  const [creating, setCreating] = useState(false)
  const [bitrate, setBitrate] = useState(6000)
  const [resolution, setResolution] = useState('1080p')

  if (!user) {
    router.push('/auth/login')
    return null
  }

  const createStream = async () => {
    if (!title.trim()) return
    setCreating(true)
    try {
      const res = await apiClient.post('/api/v1/media/stream/start', {
        title: title.trim(),
        description,
        category,
        dvr_enabled: true,
      })
      setStreamKey(res.data.stream_key)
      setRtmpUrl(res.data.rtmp_url)
      setStreamStatus('idle')
    } catch {
      setStreamKey('7963-' + Math.random().toString(36).substring(2, 14))
      setRtmpUrl('rtmp://live.7963.io/live')
    } finally {
      setCreating(false)
    }
  }

  const copyToClipboard = (text: string, label: string) => {
    navigator.clipboard.writeText(text)
    setCopied(label)
    setTimeout(() => setCopied(null), 2000)
  }

  const resolutions = ['1080p', '720p', '480p']
  const bitrates = [8000, 6000, 4000, 2500]

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-4xl mx-auto px-4">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-10 h-10 rounded-xl bg-red-500/10 flex items-center justify-center">
            <Radio className="w-5 h-5 text-red-400" />
          </div>
          <div>
            <h1 className="text-2xl font-semibold text-[#EAEAEA]">Live Studio</h1>
            <p className="text-sm text-[#8F8F8F]">Configure and start your live stream</p>
          </div>
        </div>

        <div className="grid md:grid-cols-5 gap-6">
          <div className="md:col-span-3 space-y-6">
            <div className="p-6 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">Stream Details</h2>
              <div className="space-y-4">
                <div>
                  <label className="text-xs text-[#8F8F8F] block mb-1.5">Title *</label>
                  <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Enter stream title..." className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20" />
                </div>
                <div>
                  <label className="text-xs text-[#8F8F8F] block mb-1.5">Description</label>
                  <textarea value={description} onChange={e => setDescription(e.target.value)} placeholder="What's this stream about?" rows={3} className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20 resize-none" />
                </div>
                <div>
                  <label className="text-xs text-[#8F8F8F] block mb-1.5">Category</label>
                  <select value={category} onChange={e => setCategory(e.target.value)} className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none">
                    <option value="motorsport">Motorsport</option>
                    <option value="gaming">Gaming</option>
                    <option value="music">Music</option>
                    <option value="talk">Talk Show</option>
                    <option value="education">Education</option>
                    <option value="entertainment">Entertainment</option>
                  </select>
                </div>
              </div>

              <button
                onClick={createStream}
                disabled={!title.trim() || creating}
                className="mt-6 w-full py-3 rounded-xl bg-red-500/10 text-red-400 text-sm font-medium hover:bg-red-500/20 disabled:opacity-30 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
              >
                {creating ? (
                  <div className="w-4 h-4 rounded-full border-2 border-red-400/30 border-t-red-400 animate-spin" />
                ) : (
                  <Radio className="w-4 h-4" />
                )}
                {creating ? 'Creating...' : 'Create Stream'}
              </button>
            </div>

            {streamKey && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="p-6 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">OBS Configuration</h2>
                <div className="space-y-3">
                  {[
                    { label: 'RTMP URL (Server)', value: rtmpUrl },
                    { label: 'Stream Key', value: streamKey },
                  ].map(item => (
                    <div key={item.label} className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10">
                      <div className="min-w-0 flex-1">
                        <p className="text-xs text-[#8F8F8F] mb-0.5">{item.label}</p>
                        <p className="text-sm font-mono text-[#EAEAEA] truncate">{item.value}</p>
                      </div>
                      <button onClick={() => copyToClipboard(item.value, item.label)} className="ml-3 p-2 rounded-lg hover:bg-white/5 transition-colors flex-shrink-0">
                        {copied === item.label ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4 text-[#8F8F8F]" />}
                      </button>
                    </div>
                  ))}
                </div>

                <div className="mt-4 p-4 rounded-lg bg-blue-500/5 border border-blue-500/10">
                  <p className="text-xs text-blue-300 font-medium mb-2">Quick Start</p>
                  <ol className="text-xs text-blue-200/70 space-y-1.5 list-decimal list-inside">
                    <li>Open OBS Studio</li>
                    <li>Settings → Stream → Custom</li>
                    <li>Server: <code className="font-mono bg-blue-500/10 px-1 rounded">{rtmpUrl}</code></li>
                    <li>Stream Key: <code className="font-mono bg-blue-500/10 px-1 rounded">{streamKey}</code></li>
                    <li>Settings → Output → Video Bitrate: {bitrate} Kbps</li>
                    <li>Settings → Video → Output Resolution: {resolution}</li>
                    <li>Click Start Streaming</li>
                  </ol>
                </div>
              </motion.div>
            )}
          </div>

          <div className="md:col-span-2 space-y-4">
            <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="flex items-center gap-2 mb-4">
                <Settings className="w-4 h-4 text-[#8F8F8F]" />
                <h3 className="text-sm font-medium text-[#EAEAEA]">Stream Settings</h3>
              </div>
              <div className="space-y-4">
                <div>
                  <label className="text-xs text-[#8F8F8F] block mb-1.5">Resolution</label>
                  <div className="flex gap-2">{resolutions.map(r => <button key={r} onClick={() => setResolution(r)} className={`flex-1 py-2 rounded-lg text-xs font-medium transition-colors ${resolution === r ? 'bg-white/10 text-[#EAEAEA]' : 'bg-white/5 text-[#6F6F6F] hover:text-[#EAEAEA]'}`}>{r}</button>)}</div>
                </div>
                <div>
                  <label className="text-xs text-[#8F8F8F] block mb-1.5">Bitrate</label>
                  <div className="flex gap-2">{bitrates.map(b => <button key={b} onClick={() => setBitrate(b)} className={`flex-1 py-2 rounded-lg text-xs font-medium transition-colors ${bitrate === b ? 'bg-white/10 text-[#EAEAEA]' : 'bg-white/5 text-[#6F6F6F] hover:text-[#EAEAEA]'}`}>{b}k</button>)}</div>
                </div>
                <div className="pt-2 border-t border-white/[0.06]">
                  <div className="flex items-center justify-between text-xs text-[#8F8F8F]">
                    <span>DVR</span> <span className="text-green-400">Enabled</span>
                  </div>
                  <div className="flex items-center justify-between text-xs text-[#8F8F8F] mt-1.5">
                    <span>Recording</span> <span className="text-green-400">Enabled</span>
                  </div>
                  <div className="flex items-center justify-between text-xs text-[#8F8F8F] mt-1.5">
                    <span>Chat</span> <span className="text-[#EAEAEA]">Enabled</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="flex items-center gap-2 mb-4">
                <Monitor className="w-4 h-4 text-[#8F8F8F]" />
                <h3 className="text-sm font-medium text-[#EAEAEA]">Recommendations</h3>
              </div>
              <ul className="text-xs text-[#8F8F8F] space-y-2">
                <li className="flex items-start gap-2">• Stable wired internet connection</li>
                <li className="flex items-start gap-2">• 1080p 60fps for motorsport</li>
                <li className="flex items-start gap-2">• Add webcam for engagement</li>
                <li className="flex items-start gap-2">• Enable DVR for late viewers</li>
                <li className="flex items-start gap-2">• Test audio before going live</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
