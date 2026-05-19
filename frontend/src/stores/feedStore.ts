import { create } from 'zustand'
import { FeedPost, getFeed } from '@/lib/api/feed'

interface FeedState {
  posts: FeedPost[]
  total: number
  page: number
  isLoading: boolean
  feedType: 'latest' | 'trending' | 'following'
  fetchFeed: (type?: 'latest' | 'trending' | 'following', page?: number) => Promise<void>
  loadMore: () => Promise<void>
  setFeedType: (type: 'latest' | 'trending' | 'following') => void
}

export const useFeedStore = create<FeedState>((set, get) => ({
  posts: [],
  total: 0,
  page: 1,
  isLoading: false,
  feedType: 'trending',

  fetchFeed: async (type, page = 1) => {
    set({ isLoading: true })
    try {
      const feedType = type || get().feedType
      const res = await getFeed({ feed_type: feedType, page })
      set({ posts: res.data, total: res.total, page, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },

  loadMore: async () => {
    const { page, feedType, posts } = get()
    const nextPage = page + 1
    set({ isLoading: true })
    try {
      const res = await getFeed({ feed_type: feedType, page: nextPage })
      set({ posts: [...posts, ...res.data], page: nextPage, total: res.total, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },

  setFeedType: (type) => {
    set({ feedType: type })
    get().fetchFeed(type)
  },
}))
