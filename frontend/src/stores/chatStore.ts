import { create } from 'zustand'
import { Conversation, Message, getConversations, getMessages, sendMessage } from '@/lib/api/chat'

interface ChatState {
  conversations: Conversation[]
  messages: Record<string, Message[]>
  activeConversationId: string | null
  isLoading: boolean
  fetchConversations: () => Promise<void>
  fetchMessages: (conversationId: string) => Promise<void>
  sendMessage: (conversationId: string, content: string) => Promise<void>
  setActiveConversation: (id: string | null) => void
  addMessage: (conversationId: string, message: Message) => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  messages: {},
  activeConversationId: null,
  isLoading: false,

  fetchConversations: async () => {
    set({ isLoading: true })
    try {
      const res = await getConversations()
      set({ conversations: res.data, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },

  fetchMessages: async (conversationId) => {
    set({ isLoading: true })
    try {
      const res = await getMessages(conversationId)
      set((state) => ({
        messages: { ...state.messages, [conversationId]: res.data },
        isLoading: false,
      }))
    } catch {
      set({ isLoading: false })
    }
  },

  sendMessage: async (conversationId, content) => {
    try {
      const res = await sendMessage(conversationId, content)
      set((state) => ({
        messages: {
          ...state.messages,
          [conversationId]: [
            ...(state.messages[conversationId] || []),
            res.data,
          ],
        },
      }))
    } catch (e) {
      console.error('Failed to send message:', e)
    }
  },

  setActiveConversation: (id) => {
    set({ activeConversationId: id })
    if (id) get().fetchMessages(id)
  },

  addMessage: (conversationId, message) => {
    set((state) => ({
      messages: {
        ...state.messages,
        [conversationId]: [
          ...(state.messages[conversationId] || []),
          message,
        ],
      },
    }))
  },
}))
