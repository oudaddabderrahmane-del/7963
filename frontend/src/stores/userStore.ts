import { create } from 'zustand'
import { UserResponse, firebaseAuth, getMe, updateRole } from '@/lib/api/auth'

interface UserState {
  user: UserResponse | null
  isLoading: boolean
  isAuthenticated: boolean
  setUser: (user: UserResponse | null) => void
  authenticateWithFirebase: (firebaseToken: string) => Promise<void>
  fetchMe: () => Promise<void>
  changeRole: (role: 'fan' | 'rider' | 'company') => Promise<void>
  logout: () => void
}

export const useUserStore = create<UserState>((set) => ({
  user: null,
  isLoading: false,
  isAuthenticated: false,

  setUser: (user) =>
    set({ user, isAuthenticated: !!user, isLoading: false }),

  authenticateWithFirebase: async (firebaseToken) => {
    set({ isLoading: true })
    try {
      const res = await firebaseAuth(firebaseToken)
      set({ user: res.user, isAuthenticated: true, isLoading: false })
    } catch {
      set({ isLoading: false })
    }
  },

  fetchMe: async () => {
    set({ isLoading: true })
    try {
      const user = await getMe()
      set({ user, isAuthenticated: true, isLoading: false })
    } catch {
      set({ user: null, isAuthenticated: false, isLoading: false })
    }
  },

  changeRole: async (role) => {
    try {
      const user = await updateRole(role)
      set({ user })
    } catch (e) {
      console.error('Failed to update role:', e)
    }
  },

  logout: () => {
    set({ user: null, isAuthenticated: false })
  },
}))
