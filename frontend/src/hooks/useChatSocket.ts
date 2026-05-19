'use client'

import { useEffect, useRef, useCallback, useState } from 'react'

interface ChatMessage {
  id?: string
  conversation_id: string
  user_id: string
  content: string
  message_type?: string
  media_url?: string
  timestamp: string
}

export function useChatSocket(conversationId: string | null, userId: string | null) {
  const wsRef = useRef<WebSocket | null>(null)
  const [connected, setConnected] = useState(false)
  const [typingUsers, setTypingUsers] = useState<string[]>([])
  const typingTimeoutRef = useRef<ReturnType<typeof setTimeout>>()
  const messageHandlersRef = useRef<((data: ChatMessage) => void)[]>([])
  const typingHandlersRef = useRef<((data: { user_id: string }) => void)[]>([])

  const connect = useCallback(() => {
    if (!conversationId || typeof window === 'undefined') return
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const apiUrl = process.env.NEXT_PUBLIC_SOCIAL_API_URL || 'http://localhost:8012'
    const host = apiUrl.replace(/https?:\/\//, '')
    const url = `${protocol}//${host}/api/v1/chat/ws/${conversationId}`

    const ws = new WebSocket(url)
    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)
    ws.onerror = () => setConnected(false)
    wsRef.current = ws

    return ws
  }, [conversationId])

  useEffect(() => {
    if (!conversationId) return
    const ws = connect()

    const listener = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'message') {
          messageHandlersRef.current.forEach((h) => h(data))
        } else if (data.type === 'typing') {
          setTypingUsers((prev) => {
            if (prev.includes(data.user_id)) return prev
            return [...prev, data.user_id]
          })
          clearTimeout(typingTimeoutRef.current)
          typingTimeoutRef.current = setTimeout(() => {
            setTypingUsers([])
          }, 3000)
          typingHandlersRef.current.forEach((h) => h(data))
        }
      } catch {
        /* ignore parse errors */
      }
    }

    if (ws) {
      ws.addEventListener('message', listener)
    }

    return () => {
      if (ws) {
        ws.removeEventListener('message', listener)
        ws.close()
      }
      wsRef.current = null
      setConnected(false)
    }
  }, [conversationId, connect])

  const sendMessage = useCallback(
    (content: string, messageType = 'text', mediaUrl?: string) => {
      if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return
      wsRef.current.send(
        JSON.stringify({
          type: 'message',
          conversation_id: conversationId,
          user_id: userId,
          content,
          message_type: messageType,
          media_url: mediaUrl,
          timestamp: new Date().toISOString(),
        })
      )
    },
    [conversationId, userId]
  )

  const sendTyping = useCallback(() => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return
    wsRef.current.send(
      JSON.stringify({
        type: 'typing',
        conversation_id: conversationId,
        user_id: userId,
      })
    )
  }, [conversationId, userId])

  const sendRead = useCallback(
    (messageId: string) => {
      if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return
      wsRef.current.send(
        JSON.stringify({
          type: 'read',
          conversation_id: conversationId,
          user_id: userId,
          message_id: messageId,
        })
      )
    },
    [conversationId, userId]
  )

  const onMessage = useCallback((handler: (data: ChatMessage) => void) => {
    messageHandlersRef.current.push(handler)
    return () => {
      messageHandlersRef.current = messageHandlersRef.current.filter((h) => h !== handler)
    }
  }, [])

  const onTyping = useCallback((handler: (data: { user_id: string }) => void) => {
    typingHandlersRef.current.push(handler)
    return () => {
      typingHandlersRef.current = typingHandlersRef.current.filter((h) => h !== handler)
    }
  }, [])

  return { connected, typingUsers, sendMessage, sendTyping, sendRead, onMessage, onTyping }
}
