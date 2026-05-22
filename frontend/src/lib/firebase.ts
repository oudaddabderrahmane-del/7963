'use client'

import { initializeApp, getApps, getApp } from 'firebase/app'
import {
  getAuth,
  GoogleAuthProvider,
  connectAuthEmulator,
  signInWithPopup,
  signOut,
  onAuthStateChanged,
  type Auth,
  type User,
} from 'firebase/auth'
import {
  getStorage,
  connectStorageEmulator,
  ref,
  uploadBytesResumable,
  getDownloadURL,
  type FirebaseStorage,
  type UploadTaskSnapshot,
} from 'firebase/storage'

const FIREBASE_CONFIG = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY || undefined,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN || undefined,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID || undefined,
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET || undefined,
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID || undefined,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID || undefined,
} as const

function hasValidConfig(): boolean {
  return !!(
    FIREBASE_CONFIG.apiKey &&
    FIREBASE_CONFIG.authDomain &&
    FIREBASE_CONFIG.projectId &&
    FIREBASE_CONFIG.storageBucket &&
    FIREBASE_CONFIG.appId
  )
}

let _app: ReturnType<typeof initializeApp> | null = null
let _auth: Auth | null = null
let _storage: FirebaseStorage | null = null
let _googleProvider: GoogleAuthProvider | null = null

if (typeof window !== 'undefined') {
  if (!hasValidConfig()) {
    const missing: string[] = []
    if (!FIREBASE_CONFIG.apiKey) missing.push('NEXT_PUBLIC_FIREBASE_API_KEY')
    if (!FIREBASE_CONFIG.authDomain) missing.push('NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN')
    if (!FIREBASE_CONFIG.projectId) missing.push('NEXT_PUBLIC_FIREBASE_PROJECT_ID')
    if (!FIREBASE_CONFIG.storageBucket) missing.push('NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET')
    if (!FIREBASE_CONFIG.messagingSenderId) missing.push('NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID')
    if (!FIREBASE_CONFIG.appId) missing.push('NEXT_PUBLIC_FIREBASE_APP_ID')
    console.error(
      `[firebase] Missing env vars: ${missing.join(', ')}.\n` +
      'Set these in your deployment dashboard (Cloudflare Pages → Settings → Environment Variables).\n' +
      'For local dev, add them to frontend/.env.local'
    )
  } else {
    try {
      _app = getApps().length > 0 ? getApp() : initializeApp({
        apiKey: FIREBASE_CONFIG.apiKey,
        authDomain: FIREBASE_CONFIG.authDomain,
        projectId: FIREBASE_CONFIG.projectId,
        storageBucket: FIREBASE_CONFIG.storageBucket,
        messagingSenderId: FIREBASE_CONFIG.messagingSenderId || '',
        appId: FIREBASE_CONFIG.appId,
      })
      _auth = getAuth(_app)
      _storage = getStorage(_app)
      _googleProvider = new GoogleAuthProvider()
      _googleProvider.setCustomParameters({ prompt: 'select_account' })

      if (process.env.NEXT_PUBLIC_USE_FIREBASE_EMULATOR === '1') {
        connectAuthEmulator(_auth, 'http://localhost:9099')
        connectStorageEmulator(_storage, 'localhost', 9199)
      }

      console.log('[firebase] initialized:', FIREBASE_CONFIG.projectId)
    } catch (e) {
      console.error('[firebase] init error:', e)
    }
  }
}

export const app = _app
export const auth = _auth
export const storage = _storage
export const googleProvider = _googleProvider

export function checkFirebaseConfig(): {
  ok: boolean
  configured: boolean
  authReady: boolean
  storageReady: boolean
  apiKey: string | undefined
  projectId: string | undefined
} {
  return {
    ok: hasValidConfig() && !!_auth,
    configured: hasValidConfig(),
    authReady: !!_auth,
    storageReady: !!_storage,
    apiKey: FIREBASE_CONFIG.apiKey ? FIREBASE_CONFIG.apiKey.slice(0, 8) + '...' : undefined,
    projectId: FIREBASE_CONFIG.projectId,
  }
}

export async function getFirebaseToken(forceRefresh = false): Promise<string | null> {
  if (!_auth?.currentUser) return null
  try {
    return await _auth.currentUser.getIdToken(forceRefresh)
  } catch {
    return null
  }
}

export async function uploadFile(
  bucketPath: string,
  file: File,
  onProgress?: (pct: number) => void,
): Promise<string> {
  if (!_storage) throw new Error(
    '[firebase] Storage not initialized. Check that NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET is set.'
  )
  const storageRef = ref(_storage, bucketPath)
  const task = uploadBytesResumable(storageRef, file)

  return new Promise<string>((resolve, reject) => {
    task.on(
      'state_changed',
      (snap: UploadTaskSnapshot) => {
        onProgress?.(Math.round((snap.bytesTransferred / snap.totalBytes) * 100))
      },
      (err) => reject(err),
      async () => {
        const url = await getDownloadURL(task.snapshot.ref)
        resolve(url)
      },
    )
  })
}

export { signInWithPopup, signOut, onAuthStateChanged }
export type { User, Auth, FirebaseStorage }
