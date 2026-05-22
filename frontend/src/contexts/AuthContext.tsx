'use client'

import { createContext, useContext, useEffect, useState, useCallback, type ReactNode } from 'react'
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
      console.warn('[auth] Firebase Auth not initialized')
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
      },
    )
    return unsub
  }, [])

  const signInWithGoogle = useCallback(async () => {
    if (!auth || !googleProvider) {
      setError('Firebase not initialized. Check that all NEXT_PUBLIC_FIREBASE_* env vars are set.')
      return
    }
    try {
      setError(null)
      const result = await signInWithPopup(auth, googleProvider)
      setUser(result.user)
    } catch (e: any) {
      const code = e?.code || ''
      let msg = e?.message || 'Sign-in failed'

      if (code === 'auth/popup-blocked') msg = 'Popup blocked. Allow popups for this site and try again.'
      else if (code === 'auth/popup-closed-by-user') msg = 'Sign-in cancelled.'
      else if (code === 'auth/cancelled-popup-request') msg = 'Sign-in cancelled.'
      else if (code === 'auth/unauthorized-domain') msg = 'Domain not authorized. Add it in Firebase Console → Authentication → Settings → Authorized domains.'
      else if (code === 'auth/operation-not-allowed') msg = 'Google sign-in not enabled. Enable it in Firebase Console → Authentication → Sign-in methods.'
      else if (code === 'auth/network-request-failed') msg = 'Network error. Check your connection.'
      else if (code === 'auth/invalid-api-key') msg = 'Invalid Firebase API key. Check NEXT_PUBLIC_FIREBASE_API_KEY.'

      setError(msg)
    }
  }, [])

  const logout = useCallback(async () => {
    if (!auth) return
    try {
      await signOut(auth)
      setUser(null)
      setError(null)
    } catch (e: any) {
      setError(e?.message || 'Logout failed')
    }
  }, [])

  const clearError = useCallback(() => setError(null), [])

  return (
    <AuthContext.Provider value={{ user, loading, error, signInWithGoogle, logout, clearError }}>
      {error && (
        <div className="fixed top-4 right-4 z-[9999] max-w-sm">
          <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 shadow-2xl backdrop-blur-xl">
            <div className="flex items-start gap-3">
              <svg className="w-5 h-5 text-red-400 mt-0.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-red-300 leading-relaxed">{error}</p>
              </div>
              <button onClick={clearError} className="text-red-400/60 hover:text-red-300 transition-colors shrink-0 bg-transparent border-none cursor-pointer p-0">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
