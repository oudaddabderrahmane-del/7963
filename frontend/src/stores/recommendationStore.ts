import { create } from 'zustand'
import { IdentityGraph, getIdentityGraph, getPersonalizedRecommendations } from '@/lib/api/identity'

interface RecommendationState {
  graph: IdentityGraph | null
  recommendations: {
    riders: any[]
    content: any[]
    companies: any[]
  } | null
  isLoading: boolean
  fetchGraph: () => Promise<void>
  fetchRecommendations: () => Promise<void>
}

export const useRecommendationStore = create<RecommendationState>((set) => ({
  graph: null,
  recommendations: null,
  isLoading: false,

  fetchGraph: async () => {
    set({ isLoading: true })
    try {
      const graph = await getIdentityGraph()
      set({ graph, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },

  fetchRecommendations: async () => {
    set({ isLoading: true })
    try {
      const data = await getPersonalizedRecommendations()
      set({
        recommendations: {
          riders: data.riders || [],
          content: data.content || [],
          companies: data.companies || [],
        },
        isLoading: false,
      })
    } catch {
      set({ isLoading: false })
    }
  },
}))
