'use client'

import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useNotificationStore } from '@/stores/notificationStore'
import { useWebSocket } from '@/lib/hooks/useWebSocket'
import { getNotificationWebSocket } from '@/lib/api/websocket'
import { useAuth } from '@/contexts/AuthContext'

let inFlightNotifications: any[] = []

export function useRealtimeNotifications() {
  const { user } = useAuth()
  const { setWsConnected, addRealtimeNotification, fetchNotifications } = useNotificationStore()

  useEffect(() => {
    if (!user) return
    user.getIdToken().then((token) => {
      inFlightNotifications.forEach((n) => addRealtimeNotification(n))
      inFlightNotifications = []
    }).catch(() => {})
  }, [user, addRealtimeNotification])

  const onMessage = (data: any) => {
    if (data.type === 'notification') {
      if (!user) {
        inFlightNotifications.push(data.notification)
        return
      }
      addRealtimeNotification(data.notification)
    }
  }

  const { connect, disconnect } = useWebSocket({
    url: getNotificationWebSocket(),
    onMessage,
    onStatusChange: (status) => setWsConnected(status === 'connected'),
  })

  useEffect(() => {
    connect()
    return () => disconnect()
  }, [connect, disconnect])

  useEffect(() => {
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission()
    }
  }, [])

  return null
}

export default function RealtimeBanner() {
  const { wsConnected } = useNotificationStore()
  const [show, setShow] = useState(false)

  useEffect(() => {
    setShow(true)
    const t = setTimeout(() => setShow(false), 3000)
    return () => clearTimeout(t)
  }, [wsConnected])

  return (
    <AnimatePresence>
      {show && wsConnected && (
        <motion.div
          initial={{ y: -40, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: -40, opacity: 0 }}
          className="fixed top-0 left-0 right-0 z-[9997] bg-[#111111] border-b border-white/10 py-2 px-4 text-center"
        >
          <p className="text-xs text-[#8F8F8F]">Connected — notifications are live</p>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
