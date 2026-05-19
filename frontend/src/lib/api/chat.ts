import apiClient from './client'

export interface Conversation {
  id: string
  title?: string
  is_group: boolean
  updated_at: string
}

export interface Message {
  id: string
  sender_id: string
  content?: string
  message_type: string
  media_url?: string
  is_read: boolean
  created_at: string
}

export async function getConversations(): Promise<{ data: Conversation[] }> {
  const { data } = await apiClient.get('/api/v1/chat/conversations')
  return data
}

export async function createConversation(participantIds: string[], title?: string): Promise<{ data: { id: string } }> {
  const { data } = await apiClient.post('/api/v1/chat/conversations', {
    participant_ids: participantIds,
    title,
  })
  return data
}

export async function getMessages(conversationId: string, page = 1): Promise<{ data: Message[] }> {
  const { data } = await apiClient.get(`/api/v1/chat/conversations/${conversationId}/messages`, {
    params: { page, page_size: 50 },
  })
  return data
}

export async function sendMessage(conversationId: string, content: string, messageType = 'text'): Promise<{ data: Message }> {
  const { data } = await apiClient.post(`/api/v1/chat/conversations/${conversationId}/messages`, {
    content,
    message_type: messageType,
  })
  return data
}
