'use client'

import { useEffect, useRef, useCallback } from 'react'

interface WebSocketOptions {
  url: string
  onMessage: (data: any) => void
  onStatusChange?: (status: 'connecting' | 'connected' | 'disconnected' | 'error') => void
  reconnectInterval?: number
  maxReconnects?: number
}

export function useWebSocket({
  url,
  onMessage,
  onStatusChange,
  reconnectInterval = 5000,
  maxReconnects = 10,
}: WebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectCount = useRef(0)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout>>()

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    onStatusChange?.('connecting')

    try {
      const ws = new WebSocket(url)

      ws.onopen = () => {
        reconnectCount.current = 0
        onStatusChange?.('connected')
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          onMessage(data)
        } catch {
          onMessage(event.data)
        }
      }

      ws.onclose = () => {
        onStatusChange?.('disconnected')
        if (reconnectCount.current < maxReconnects) {
          reconnectTimer.current = setTimeout(() => {
            reconnectCount.current++
            connect()
          }, reconnectInterval)
        }
      }

      ws.onerror = () => {
        onStatusChange?.('error')
        ws.close()
      }

      wsRef.current = ws
    } catch {
      onStatusChange?.('error')
      if (reconnectCount.current < maxReconnects) {
        reconnectTimer.current = setTimeout(() => {
          reconnectCount.current++
          connect()
        }, reconnectInterval)
      }
    }
  }, [url, onMessage, onStatusChange, reconnectInterval, maxReconnects])

  const disconnect = useCallback(() => {
    clearTimeout(reconnectTimer.current)
    reconnectCount.current = maxReconnects
    wsRef.current?.close()
    wsRef.current = null
  }, [maxReconnects])

  const send = useCallback((data: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data))
    }
  }, [])

  useEffect(() => {
    return () => {
      clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [])

  return { connect, disconnect, send }
}
