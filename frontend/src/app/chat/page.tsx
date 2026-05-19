'use client'

import { useState, useEffect, useCallback, useRef, Suspense } from 'react'
import { useSearchParams, useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import {
  getConversations,
  getMessages,
  createDirectChat,
  sendMessage as sendMessageApi,
  getUnreadCounts,
  type Conversation,
  type Message,
} from '@/lib/api/social'
import { useChatSocket } from '@/hooks/useChatSocket'

interface LocalMessage extends Message {
  pending?: boolean
}

const EMOJI_LIST = [
  '\u{1F600}', '\u{1F603}', '\u{1F604}', '\u{1F601}', '\u{1F606}', '\u{1F605}',
  '\u{1F602}', '\u{1F923}', '\u{1F60A}', '\u{1F607}', '\u{1F642}', '\u{1F643}',
  '\u{1F609}', '\u{1F60C}', '\u{1F60D}', '\u{1F618}', '\u{1F617}', '\u{1F619}',
  '\u{1F61A}', '\u{263A}', '\u{1F61B}', '\u{1F61C}', '\u{1F61D}', '\u{1F911}',
  '\u{1F913}', '\u{1F60E}', '\u{1F921}', '\u{1F920}', '\u{1F973}', '\u{1F60F}',
  '\u{1F612}', '\u{1F61E}', '\u{1F61F}', '\u{1F622}', '\u{1F62D}', '\u{1F62E}',
  '\u{1F62B}', '\u{1F634}', '\u{1F635}', '\u{1F631}', '\u{1F632}', '\u{1F92A}',
  '\u{1F92F}', '\u{1F922}', '\u{1F92E}', '\u{1F927}', '\u{1F607}', '\u{1F92D}',
  '\u{2764}', '\u{1F498}', '\u{1F49B}', '\u{1F49A}', '\u{1F499}', '\u{1F49C}',
  '\u{1F90D}', '\u{1F90E}', '\u{1F5A4}', '\u{1F4AF}', '\u{1F525}', '\u{1F44D}',
  '\u{1F44E}', '\u{1F44C}', '\u{1F44A}', '\u{1F44F}', '\u{1F64F}', '\u{1F389}',
  '\u{1F381}', '\u{1F3B0}', '\u{1F3A8}', '\u{1F3AC}', '\u{1F4A1}', '\u{1F4AC}',
]

function formatTime(dateStr: string): string {
  const d = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return 'now'
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  if (hours < 48) return 'yesterday'
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

function formatTimeFull(dateStr: string): string {
  const d = new Date(dateStr)
  return d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
}

function getInitials(name: string): string {
  return name
    .split(' ')
    .map((s) => s[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
}

function getConversationName(conv: Conversation, userId: string): string {
  if (conv.name) return conv.name
  return conv.participants.filter((p) => p !== userId)[0] || 'Unknown'
}

function getConversationAvatar(conv: Conversation, userId: string): string {
  return getInitials(getConversationName(conv, userId))
}

function ChatContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { user } = useAuth()
  const userId = user?.uid || null

  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selectedConv, setSelectedConv] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<LocalMessage[]>([])
  const [unreadMap, setUnreadMap] = useState<Record<string, number>>({})
  const [loading, setLoading] = useState(true)
  const [messagesLoading, setMessagesLoading] = useState(false)
  const [inputText, setInputText] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [rightPanelOpen, setRightPanelOpen] = useState(false)
  const [showNewChat, setShowNewChat] = useState(false)
  const [showEmojiPicker, setShowEmojiPicker] = useState(false)
  const [newChatSearch, setNewChatSearch] = useState('')
  const [newChatResults, setNewChatResults] = useState<any[]>([])
  const [creatingChat, setCreatingChat] = useState(false)
  const [sendingMessage, setSendingMessage] = useState(false)

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const emojiPickerRef = useRef<HTMLDivElement>(null)

  const { connected, typingUsers, sendMessage: wsSendMessage, sendTyping, sendRead, onMessage } =
    useChatSocket(selectedConv?.id || null, userId)

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages, scrollToBottom])

  useEffect(() => {
    if (!userId) return
    const fetch = async () => {
      try {
        const [convs, unread] = await Promise.all([getConversations(), getUnreadCounts()])
        setConversations(convs)
        const umap: Record<string, number> = {}
        unread.forEach((u) => {
          umap[u.conversation_id] = u.unread_count
        })
        setUnreadMap(umap)
      } catch {
        /* ignore */
      } finally {
        setLoading(false)
      }
    }
    fetch()
  }, [userId])

  useEffect(() => {
    const convId = searchParams.get('conv')
    if (convId && conversations.length > 0) {
      const found = conversations.find((c) => c.id === convId)
      if (found) {
        setSelectedConv(found)
      }
    }
  }, [searchParams, conversations])

  const handleSelectConversation = useCallback(
    (conv: Conversation) => {
      setSelectedConv(conv)
      setSidebarOpen(false)
      router.replace(`/chat?conv=${conv.id}`, { scroll: false })
      setMessagesLoading(true)
      setMessages([])
      getMessages(conv.id)
        .then((res) => {
          const msgs: LocalMessage[] = (res.data || []).map((m: Message) => ({ ...m }))
          setMessages(msgs)
          setUnreadMap((prev) => ({ ...prev, [conv.id]: 0 }))
        })
        .catch(() => {
          /* ignore */
        })
        .finally(() => setMessagesLoading(false))
    },
    [router]
  )

  useEffect(() => {
    if (!onMessage) return
    const unsub = onMessage((data) => {
      if (!data.user_id || !data.content) return
      setMessages((prev) => {
        if (prev.some((m) => m.content === data.content && m.sender_id === data.user_id && m.pending)) {
          return prev
        }
        const newMsg: LocalMessage = {
          id: data.id || `temp-${Date.now()}`,
          sender_id: data.user_id,
          content: data.content,
          message_type: data.message_type || 'text',
          media_url: data.media_url,
          is_read: false,
          created_at: data.timestamp || new Date().toISOString(),
        }
        return [...prev, newMsg]
      })
    })
    return unsub
  }, [onMessage])

  const typingThrottleRef = useRef<number>(0)
  useEffect(() => {
    if (!inputText.trim() || !selectedConv) return
    const now = Date.now()
    if (now - typingThrottleRef.current < 2000) return
    typingThrottleRef.current = now
    sendTyping()
  }, [inputText, selectedConv, sendTyping])

  const handleSendMessage = useCallback(async () => {
    if (!inputText.trim() || !selectedConv || !userId) return
    const content = inputText.trim()
    setInputText('')
    setSendingMessage(true)

    const optimistic: LocalMessage = {
      id: `temp-${Date.now()}`,
      sender_id: userId,
      content,
      message_type: 'text',
      is_read: false,
      created_at: new Date().toISOString(),
      pending: true,
    }
    setMessages((prev) => [...prev, optimistic])

    wsSendMessage(content)

    try {
      const saved = await sendMessageApi(selectedConv.id, content)
      setMessages((prev) =>
        prev.map((m) => (m.id === optimistic.id ? { ...saved, pending: false } : m))
      )
    } catch {
      /* message sent via WS, REST might fail silently */
      setMessages((prev) =>
        prev.map((m) => (m.id === optimistic.id ? { ...m, pending: false } : m))
      )
    } finally {
      setSendingMessage(false)
    }
  }, [inputText, selectedConv, userId, wsSendMessage])

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        handleSendMessage()
      }
    },
    [handleSendMessage]
  )

  const handleNewChatSearch = useCallback(async (q: string) => {
    setNewChatSearch(q)
    if (q.length < 2) {
      setNewChatResults([])
      return
    }
    try {
      const { searchUsers } = await import('@/lib/api/social')
      const results = await searchUsers(q)
      setNewChatResults(results || [])
    } catch {
      setNewChatResults([])
    }
  }, [])

  const handleStartNewChat = useCallback(
    async (targetUserId: string) => {
      if (creatingChat) return
      setCreatingChat(true)
      try {
        const conv = await createDirectChat(targetUserId)
        setConversations((prev) => {
          if (prev.some((c) => c.id === conv.id)) return prev
          return [conv, ...prev]
        })
        handleSelectConversation(conv)
        setShowNewChat(false)
        setNewChatSearch('')
        setNewChatResults([])
      } catch {
        /* ignore */
      } finally {
        setCreatingChat(false)
      }
    },
    [creatingChat, handleSelectConversation]
  )

  const filteredConversations = conversations.filter((conv) => {
    if (!searchQuery) return true
    const name = getConversationName(conv, userId || '')
    return name.toLowerCase().includes(searchQuery.toLowerCase())
  })

  const otherParticipantId = selectedConv
    ? selectedConv.participants.find((p) => p !== userId)
    : null

  const isTyping = typingUsers.length > 0 && typingUsers.some((u) => u !== userId)

  const renderSidebar = () => (
    <div className="flex flex-col h-full">
      <div className="p-4 border-b border-white/10">
        <div className="relative">
          <input
            type="text"
            placeholder="Search conversations..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-3 py-2 text-sm bg-white/[0.04] border border-white/10 rounded-lg text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 transition-colors"
          />
          <svg className="absolute left-3 top-2.5 w-3.5 h-3.5 text-white/25" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
        </div>
        <button
          onClick={() => setShowNewChat(true)}
          className="mt-3 w-full px-4 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 hover:border-white/20 rounded-lg text-white/60 hover:text-white transition-all"
        >
          New Chat
        </button>
      </div>
      <div className="flex-1 overflow-y-auto">
        {filteredConversations.length === 0 && (
          <div className="p-4 text-center">
            <p className="text-white/25 text-sm">No conversations found</p>
            <p className="text-white/15 text-xs mt-1">Search users to start a new chat</p>
          </div>
        )}
        {filteredConversations.map((conv) => {
          const isSelected = selectedConv?.id === conv.id
          const convName = getConversationName(conv, userId || '')
          const initials = getConversationAvatar(conv, userId || '')
          const unread = unreadMap[conv.id] || 0
          const lastMsg = conv.last_message?.content || ''

          return (
            <button
              key={conv.id}
              onClick={() => handleSelectConversation(conv)}
              className={`w-full px-4 py-3 flex items-start gap-3 transition-all text-left hover:bg-white/[0.03] ${
                isSelected ? 'bg-white/[0.06] border-l-2 border-[#00d4ff]' : 'border-l-2 border-transparent'
              }`}
            >
              <div className={`w-10 h-10 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                conv.type === 'group' ? 'bg-[#00d4ff]/20 text-[#00d4ff]' : 'bg-white/10 text-white/60'
              }`}>
                {conv.type === 'group' ? 'G' : initials}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <span className={`text-sm font-semibold truncate ${isSelected ? 'text-white' : 'text-white/70'}`}>
                    {convName}
                  </span>
                  <span className="text-[10px] text-white/25 shrink-0 ml-2">
                    {conv.last_message?.created_at ? formatTime(conv.last_message.created_at) : ''}
                  </span>
                </div>
                <p className="text-xs text-white/35 truncate mt-0.5">
                  {lastMsg || (conv.type === 'group' ? `${conv.participants.length} members` : 'No messages yet')}
                </p>
              </div>
              {unread > 0 && (
                <div className="w-5 h-5 rounded-full bg-[#00d4ff] flex items-center justify-center shrink-0 mt-1">
                  <span className="text-[10px] font-bold text-black">{unread > 9 ? '9+' : unread}</span>
                </div>
              )}
            </button>
          )
        })}
      </div>
    </div>
  )

  const renderMessages = () => (
    <div className="flex flex-col h-full">
      {selectedConv ? (
        <>
          <div className="flex items-center gap-3 px-6 py-4 border-b border-white/10 shrink-0">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden w-8 h-8 rounded-lg flex items-center justify-center text-white/40 hover:text-white hover:bg-white/[0.06] transition-all"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" />
              </svg>
            </button>
            <div className={`w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
              selectedConv.type === 'group' ? 'bg-[#00d4ff]/20 text-[#00d4ff]' : 'bg-white/10 text-white/60'
            }`}>
              {selectedConv.type === 'group' ? 'G' : getConversationAvatar(selectedConv, userId || '')}
            </div>
            <div className="flex-1 min-w-0">
              <h3 className="text-sm font-semibold text-white truncate">
                {getConversationName(selectedConv, userId || '')}
              </h3>
              <p className="text-[11px] text-white/30">
                {connected ? (
                  <span className="flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-green-400 shadow-[0_0_4px_rgba(74,222,128,0.5)]" />
                    Connected
                  </span>
                ) : (
                  <span className="flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-white/20" />
                    Connecting...
                  </span>
                )}
              </p>
            </div>
            <div className="flex items-center gap-1">
              <button
                onClick={() => setRightPanelOpen(!rightPanelOpen)}
                className={`w-8 h-8 rounded-lg flex items-center justify-center transition-all ${
                  rightPanelOpen ? 'bg-white/[0.08] text-[#00d4ff]' : 'text-white/30 hover:text-white hover:bg-white/[0.06]'
                }`}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06A1.65 1.65 0 0019.32 9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z" />
                </svg>
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto px-6 py-4 space-y-3">
            {messagesLoading ? (
              <div className="flex items-center justify-center h-full">
                <div className="flex gap-1">
                  <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            ) : messages.length === 0 ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-center">
                  <div className="w-16 h-16 mx-auto rounded-full bg-white/[0.04] flex items-center justify-center mb-3">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/20">
                      <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
                    </svg>
                  </div>
                  <p className="text-white/30 text-sm">No messages yet</p>
                  <p className="text-white/15 text-xs mt-1">Send a message to start the conversation</p>
                </div>
              </div>
            ) : (
              messages.map((msg, i) => {
                const isOwn = msg.sender_id === userId
                const showTime = i === 0 || new Date(msg.created_at).getTime() - new Date(messages[i - 1]?.created_at || 0).getTime() > 300000

                return (
                  <div key={msg.id}>
                    {showTime && i > 0 && (
                      <div className="flex items-center gap-3 py-2">
                        <div className="flex-1 h-px bg-white/5" />
                        <span className="text-[10px] text-white/20 font-mono">{formatTimeFull(msg.created_at)}</span>
                        <div className="flex-1 h-px bg-white/5" />
                      </div>
                    )}
                    <div className={`flex ${isOwn ? 'justify-end' : 'justify-start'} ${msg.pending ? 'opacity-60' : ''}`}>
                      <div className={`max-w-[75%] lg:max-w-[55%] ${isOwn ? 'order-1' : 'order-1'}`}>
                        <div
                          className={`px-4 py-2.5 text-sm leading-relaxed ${
                            isOwn
                              ? 'bg-[#00d4ff] text-black rounded-t-xl rounded-l-xl'
                              : 'bg-white/[0.06] text-white/80 rounded-t-xl rounded-r-xl'
                          } ${i === messages.length - 1 ? (isOwn ? 'rounded-br-xl' : 'rounded-bl-xl') : (isOwn ? 'rounded-b-xl' : 'rounded-b-xl')}`}
                        >
                          {selectedConv.type === 'group' && !isOwn && (
                            <p className="text-[10px] font-semibold text-white/40 mb-1 uppercase tracking-wider">
                              {msg.sender_id}
                            </p>
                          )}
                          <p className="whitespace-pre-wrap break-words">{msg.content}</p>
                          <div className={`flex items-center justify-end gap-1 mt-1 ${isOwn ? '' : ''}`}>
                            <span className={`text-[10px] ${isOwn ? 'text-black/50' : 'text-white/25'}`}>
                              {formatTimeFull(msg.created_at)}
                            </span>
                            {isOwn && (
                              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={msg.is_read ? 'text-[#00d4ff]' : 'text-black/40'}>
                                <polyline points="20 6 9 17 4 12" />
                              </svg>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )
              })
            )}
            {isTyping && (
              <div className="flex items-center gap-2 text-xs text-white/40 italic">
                <div className="flex gap-0.5">
                  <div className="w-1.5 h-1.5 rounded-full bg-white/30 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-1.5 h-1.5 rounded-full bg-white/30 animate-bounce" style={{ animationDelay: '200ms' }} />
                  <div className="w-1.5 h-1.5 rounded-full bg-white/30 animate-bounce" style={{ animationDelay: '400ms' }} />
                </div>
                Someone is typing...
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="px-4 py-3 border-t border-white/10 shrink-0">
            <div className="flex items-end gap-2">
              <div className="relative flex-1">
                <input
                  ref={inputRef}
                  type="text"
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Type a message..."
                  className="w-full px-4 py-3 pr-12 text-sm bg-white/[0.04] border border-white/10 rounded-xl text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 transition-colors"
                />
                <div className="absolute right-2 bottom-2 flex items-center gap-1">
                  <button
                    onClick={() => setShowEmojiPicker(!showEmojiPicker)}
                    className="w-7 h-7 rounded-lg flex items-center justify-center text-white/30 hover:text-white hover:bg-white/[0.08] transition-all"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" /><path d="M8 14s1.5 2 4 2 4-2 4-2" /><line x1="9" y1="9" x2="9.01" y2="9" /><line x1="15" y1="9" x2="15.01" y2="9" />
                    </svg>
                  </button>
                  {showEmojiPicker && (
                    <div
                      ref={emojiPickerRef}
                      className="absolute bottom-12 right-0 w-[280px] bg-[#1a1a1a] border border-white/10 rounded-xl p-3 shadow-2xl z-50"
                    >
                      <div className="grid grid-cols-7 gap-1">
                        {EMOJI_LIST.map((emoji, i) => (
                          <button
                            key={i}
                            onClick={() => {
                              setInputText((prev) => prev + emoji)
                              inputRef.current?.focus()
                            }}
                            className="w-8 h-8 flex items-center justify-center text-lg hover:bg-white/[0.08] rounded-lg transition-colors"
                          >
                            {emoji}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
              <button
                onClick={() => {
                  const fileInput = document.getElementById('file-upload') as HTMLInputElement
                  fileInput?.click()
                }}
                className="w-10 h-10 rounded-xl flex items-center justify-center text-white/30 hover:text-white hover:bg-white/[0.08] transition-all shrink-0"
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21.44 11.05l-9.19 9.19a6 6 0 01-8.49-8.49l9.19-9.19a4 4 0 015.66 5.66l-9.2 9.19a2 2 0 01-2.83-2.83l8.49-8.48" />
                </svg>
              </button>
              <input id="file-upload" type="file" className="hidden" />
              <button
                onClick={handleSendMessage}
                disabled={!inputText.trim() || sendingMessage}
                className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 transition-all ${
                  inputText.trim() && !sendingMessage
                    ? 'bg-[#00d4ff] text-black hover:shadow-[0_0_20px_rgba(0,212,255,0.3)]'
                    : 'bg-white/[0.06] text-white/20'
                }`}
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <line x1="22" y1="2" x2="11" y2="13" /><polygon points="22 2 15 22 11 13 2 9 22 2" />
                </svg>
              </button>
            </div>
          </div>
        </>
      ) : (
        <div className="flex items-center justify-center h-full">
          <div className="text-center">
            <div className="w-20 h-20 mx-auto rounded-full bg-white/[0.03] flex items-center justify-center mb-4">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/15">
                <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-white/40">Select a conversation</h3>
            <p className="text-sm text-white/20 mt-2 max-w-sm mx-auto">
              Choose a conversation from the sidebar or start a new one to begin chatting
            </p>
          </div>
        </div>
      )}
    </div>
  )

  const renderRightPanel = () => (
    <div className="w-[280px] border-l border-white/10 flex flex-col shrink-0">
      <div className="p-5 text-center border-b border-white/10">
        <div className="w-16 h-16 mx-auto rounded-full bg-white/10 flex items-center justify-center text-lg font-bold text-white/60 mb-3">
          {selectedConv ? getConversationAvatar(selectedConv, userId || '') : '?'}
        </div>
        <h4 className="text-sm font-semibold text-white truncate">
          {selectedConv ? getConversationName(selectedConv, userId || '') : 'No user selected'}
        </h4>
        <p className="text-[11px] text-white/30 mt-1">
          {connected ? (
            <span className="flex items-center justify-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-green-400 shadow-[0_0_4px_rgba(74,222,128,0.5)]" />
              Online
            </span>
          ) : (
            <span className="flex items-center justify-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-white/20" />
              Offline
            </span>
          )}
        </p>
      </div>
      <div className="flex-1 overflow-y-auto p-5">
        <div className="space-y-4">
          <div>
            <h5 className="text-[10px] font-semibold uppercase tracking-widest text-white/25 mb-2">Info</h5>
            <div className="space-y-2 text-xs">
              {selectedConv && (
                <>
                  <div className="flex justify-between">
                    <span className="text-white/30">Type</span>
                    <span className="text-white/60 capitalize">{selectedConv.type}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/30">Participants</span>
                    <span className="text-white/60">{selectedConv.participants.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/30">Created</span>
                    <span className="text-white/60">{formatTime(selectedConv.created_at)}</span>
                  </div>
                </>
              )}
            </div>
          </div>
          <div className="h-px bg-white/5" />
          <div>
            <h5 className="text-[10px] font-semibold uppercase tracking-widest text-white/25 mb-3">Shared Media</h5>
            <div className="grid grid-cols-3 gap-2">
              <div className="aspect-square rounded-lg bg-white/[0.04] flex items-center justify-center">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/15">
                  <rect x="3" y="3" width="18" height="18" rx="2" ry="2" /><circle cx="8.5" cy="8.5" r="1.5" /><polyline points="21 15 16 10 5 21" />
                </svg>
              </div>
              <div className="aspect-square rounded-lg bg-white/[0.04] flex items-center justify-center">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/15">
                  <rect x="3" y="3" width="18" height="18" rx="2" ry="2" /><circle cx="8.5" cy="8.5" r="1.5" /><polyline points="21 15 16 10 5 21" />
                </svg>
              </div>
              <div className="aspect-square rounded-lg bg-white/[0.04] flex items-center justify-center">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/15">
                  <rect x="3" y="3" width="18" height="18" rx="2" ry="2" /><circle cx="8.5" cy="8.5" r="1.5" /><polyline points="21 15 16 10 5 21" />
                </svg>
              </div>
            </div>
            <p className="text-[10px] text-white/15 text-center mt-2">No shared media yet</p>
          </div>
        </div>
      </div>
    </div>
  )

  if (loading) {
    return (
      <div className="min-h-screen bg-black pt-16 flex items-center justify-center">
        <div className="flex gap-1">
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-black pt-16">
      <div className="grain-overlay" />
      <div className="h-[calc(100vh-64px)] flex">
        <div className="hidden lg:flex w-[300px] border-r border-white/10 flex-col shrink-0">
          {renderSidebar()}
        </div>

        {sidebarOpen && (
          <div className="fixed inset-0 z-40 lg:hidden">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setSidebarOpen(false)} />
            <div className="absolute left-0 top-0 bottom-0 w-[320px] bg-black border-r border-white/10 shadow-2xl">
              {renderSidebar()}
            </div>
          </div>
        )}

        <div className="flex-1 flex flex-col min-w-0">
          {renderMessages()}
        </div>

        {rightPanelOpen && selectedConv && (
          <div className="hidden lg:flex">
            {renderRightPanel()}
          </div>
        )}
      </div>

      {showNewChat && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => { setShowNewChat(false); setNewChatResults([]); setNewChatSearch('') }} />
          <div className="relative w-full max-w-md mx-4 bg-[#1a1a1a] border border-white/10 rounded-2xl shadow-2xl overflow-hidden">
            <div className="p-5 border-b border-white/10">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-base font-semibold text-white">New Conversation</h3>
                <button
                  onClick={() => { setShowNewChat(false); setNewChatResults([]); setNewChatSearch('') }}
                  className="w-7 h-7 rounded-lg flex items-center justify-center text-white/30 hover:text-white hover:bg-white/[0.08] transition-all"
                >
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
                  </svg>
                </button>
              </div>
              <input
                type="text"
                placeholder="Search users by name..."
                value={newChatSearch}
                onChange={(e) => handleNewChatSearch(e.target.value)}
                className="w-full px-4 py-2.5 text-sm bg-white/[0.04] border border-white/10 rounded-lg text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 transition-colors"
                autoFocus
              />
            </div>
            <div className="max-h-[320px] overflow-y-auto p-2">
              {newChatSearch.length < 2 ? (
                <div className="p-4 text-center">
                  <p className="text-white/25 text-xs">Type at least 2 characters to search</p>
                </div>
              ) : newChatResults.length === 0 ? (
                <div className="p-4 text-center">
                  <p className="text-white/25 text-xs">No users found</p>
                </div>
              ) : (
                newChatResults.map((result: any) => (
                  <button
                    key={result.id || result.user_id}
                    onClick={() => handleStartNewChat(result.user_id || result.id)}
                    disabled={creatingChat}
                    className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl hover:bg-white/[0.04] transition-all disabled:opacity-50"
                  >
                    <div className="w-9 h-9 rounded-full bg-white/10 flex items-center justify-center text-xs font-bold text-white/60">
                      {(result.name || result.username || '?').charAt(0).toUpperCase()}
                    </div>
                    <div className="flex-1 text-left min-w-0">
                      <p className="text-sm font-medium text-white/80 truncate">{result.name || result.username || 'Unknown'}</p>
                      <p className="text-[11px] text-white/30 truncate">@{result.username || 'unknown'}</p>
                    </div>
                    <div className="text-[11px] text-[#00d4ff] font-semibold shrink-0">
                      {creatingChat ? '...' : 'Chat'}
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default function ChatPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-black pt-16 flex items-center justify-center">
        <div className="flex gap-1">
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 rounded-full bg-white/20 animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    }>
      <ChatContent />
    </Suspense>
  )
}
