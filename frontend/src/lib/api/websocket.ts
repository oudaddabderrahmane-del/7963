const WS_BASE = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

export function getNotificationWebSocket(token?: string): string {
  const base = `${WS_BASE}/ws/notifications/`
  return token ? `${base}?token=${token}` : base
}

export function getLiveWebSocket(eventId?: string): string {
  if (eventId) return `${WS_BASE}/ws/live/${eventId}/`
  return `${WS_BASE}/ws/live/`
}

export function getChatWebSocket(chatId: string, token?: string): string {
  const base = `${WS_BASE}/ws/chat/${chatId}/`
  return token ? `${base}?token=${token}` : base
}
