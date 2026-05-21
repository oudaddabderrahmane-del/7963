'use client'

import { createContext, useContext, useEffect, useState, ReactNode, useCallback } from 'react'
import { signInWithPopup, signOut, onAuthStateChanged, type User } from 'firebase/auth'
import { auth, googleProvider } from '@/lib/firebase'

interface AuthContextType {
  user: User | null
  loading: boolean
  error: string | null
  signInWithGoogle: () => Promise<void>
  logout: () => Promise<void>
  clearError: () => void
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  loading: true,
  error: null,
  signInWithGoogle: async () => {},
  logout: async () => {},
  clearError: () => {},
})

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!auth) {
      console.warn('[auth] Firebase Auth not initialized — auth disabled')
      setLoading(false)
      return
    }
    const unsub = onAuthStateChanged(
      auth,
      (u) => {
        setUser(u)
        setLoading(false)
      },
      (err) => {
        console.error('[auth] onAuthStateChanged error:', err)
        setError(err.message)
        setLoading(false)
      }
    )
    return unsub
  }, [])

  const signInWithGoogle = useCallback(async () => {
    if (!auth || !googleProvider) {
      const msg = 'Firebase not initialized. Check your .env.local config.'
      setError(msg)
      return
    }
    try {
      setError(null)
      const result = await signInWithPopup(auth, googleProvider)
      setUser(result.user)
    } catch (e: any) {
      const code = e?.code || ''
      let msg = e?.message || 'Sign-in failed'

      if (code === 'auth/popup-blocked') msg = 'Popup was blocked by your browser. Allow popups and try again.'
      else if (code === 'auth/popup-closed-by-user') msg = 'Sign-in cancelled. Try again.'
      else if (code === 'auth/cancelled-popup-request') msg = 'Sign-in cancelled.'
      else if (code === 'auth/unauthorized-domain') msg = 'This domain is not authorized for Firebase Auth. Add it in Firebase Console > Authentication > Settings > Authorized domains.'
      else if (code === 'auth/operation-not-allowed') msg = 'Google sign-in is not enabled. Enable it in Firebase Console > Authentication > Sign-in methods.'
      else if (code === 'auth/network-request-failed') msg = 'Network error. Check your internet connection.'
      else if (code === 'auth/invalid-api-key') msg = 'Invalid Firebase API key. Check your .env.local config.'

      setError(msg)
      console.error('[auth] Sign-in error:', code, e)
    }
  }, [])

  const logout = useCallback(async () => {
    if (!auth) return
    try {
      await signOut(auth)
      setUser(null)
    } catch (e: any) {
      setError(e?.message || 'Logout failed')
    }
  }, [])

  const clearError = useCallback(() => setError(null), [])

  return (
    <AuthContext.Provider value={{ user, loading, error, signInWithGoogle, logout, clearError }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
