'use client'

import { useState } from 'react'

const conversations = [
  { name: 'Maxime R.', lastMsg: 'Sounds good, let me review the contract', time: '5 min ago', unread: 2, online: true },
  { name: 'Sarah K.', lastMsg: 'When is the next event?', time: '1 hour ago', unread: 0, online: true },
  { name: 'Alex T.', lastMsg: 'Thanks for the opportunity!', time: '3 hours ago', unread: 0, online: false },
  { name: 'Lucas M.', lastMsg: 'I accept the sponsorship terms', time: '1 day ago', unread: 0, online: false },
]

export default function ChatPage() {
  const [msg, setMsg] = useState('')
  const [activeChat, setActiveChat] = useState(0)

  return (
    <div className="h-[calc(100vh-6rem)] max-w-6xl mx-auto">
      <div className="flex h-full glass-card !p-0 !rounded-xl overflow-hidden">
        <div className="w-80 border-r border-white/10 shrink-0">
          <div className="p-4 border-b border-white/10">
            <input className="input-futuristic !text-xs" placeholder="Search messages..." />
          </div>
          <div className="overflow-y-auto h-[calc(100%-4rem)]">
            {conversations.map((c, i) => (
              <button key={c.name} onClick={() => setActiveChat(i)}
                className={`w-full text-left p-4 border-b border-white/5 transition-colors ${activeChat === i ? 'bg-white/[0.06]' : 'hover:bg-white/[0.03]'}`}>
                <div className="flex items-center gap-3">
                  <div className="relative">
                    <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center text-sm">🏁</div>
                    {c.online && <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-green-400 rounded-full border-2 border-black" />}
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-white">{c.name}</span>
                      <span className="text-[10px] text-white/30">{c.time}</span>
                    </div>
                    <div className="text-xs text-white/40 truncate mt-0.5">{c.lastMsg}</div>
                  </div>
                  {c.unread > 0 && <span className="w-5 h-5 rounded-full bg-white text-black text-[10px] font-bold flex items-center justify-center">{c.unread}</span>}
                </div>
              </button>
            ))}
          </div>
        </div>
        <div className="flex-1 flex flex-col">
          <div className="p-4 border-b border-white/10 flex items-center gap-3">
            <div className="relative">
              <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center">🏁</div>
              <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-green-400 rounded-full border-2 border-black" />
            </div>
            <div>
              <div className="text-sm font-medium text-white">{conversations[activeChat].name}</div>
              <div className="text-[10px] text-green-400">Online</div>
            </div>
          </div>
          <div className="flex-1 p-4 overflow-y-auto space-y-4">
            {[
              { from: 'them', text: 'Hi! I received your sponsorship offer.' },
              { from: 'me', text: 'Great! We are very interested in working with you.' },
              { from: 'them', text: 'The terms look good. Can we discuss the details?' },
            ].map((m, i) => (
              <div key={i} className={`flex ${m.from === 'me' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[70%] p-3 rounded-xl text-sm ${
                  m.from === 'me' ? 'bg-white text-black rounded-br-sm' : 'bg-white/10 text-white/80 rounded-bl-sm'
                }`}>{m.text}</div>
              </div>
            ))}
          </div>
          <div className="p-4 border-t border-white/10">
            <div className="flex gap-3">
              <input value={msg} onChange={(e) => setMsg(e.target.value)} className="input-futuristic flex-1" placeholder="Type a message... (supports text, image, PDF)" />
              <button className="btn-primary !px-6 !text-xs">Send</button>
            </div>
            <div className="flex gap-3 mt-2 text-[10px] text-white/30">
              <button className="hover:text-white transition-colors">📷 Image</button>
              <button className="hover:text-white transition-colors">🎤 Voice</button>
              <button className="hover:text-white transition-colors">📄 PDF</button>
              <button className="hover:text-white transition-colors">📅 Schedule Call</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
