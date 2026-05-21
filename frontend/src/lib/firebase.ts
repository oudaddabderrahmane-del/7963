'use client'

import { initializeApp, getApps, getApp, type FirebaseApp } from 'firebase/app'
import {
  getAuth,
  GoogleAuthProvider,
  connectAuthEmulator,
  type Auth,
  type User,
} from 'firebase/auth'
import {
  getStorage,
  connectStorageEmulator,
  type FirebaseStorage,
} from 'firebase/storage'

interface FirebaseConfig {
  apiKey: string
  authDomain: string
  projectId: string
  storageBucket: string
  messagingSenderId: string
  appId: string
}

function validateConfig(): FirebaseConfig | null {
  const required = [
    'NEXT_PUBLIC_FIREBASE_API_KEY',
    'NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN',
    'NEXT_PUBLIC_FIREBASE_PROJECT_ID',
    'NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET',
    'NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID',
    'NEXT_PUBLIC_FIREBASE_APP_ID',
  ] as const

  const missing: string[] = []
  for (const key of required) {
    if (!process.env[key]) missing.push(key)
  }

  if (missing.length > 0) {
    if (typeof window !== 'undefined') {
      console.error(
        `[firebase] Missing env vars: ${missing.join(', ')}. ` +
        'Auth, Storage, and upload features will not work.'
      )
    }
    return null
  }

  return {
    apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY!,
    authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN!,
    projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID!,
    storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET!,
    messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID!,
    appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID!,
  }
}

let _app: FirebaseApp | null = null
let _auth: Auth | null = null
let _storage: FirebaseStorage | null = null
let _googleProvider: GoogleAuthProvider | null = null

if (typeof window !== 'undefined') {
  const config = validateConfig()

  if (config) {
    try {
      _app = getApps().length ? getApp() : initializeApp(config)
      _auth = getAuth(_app)
      _storage = getStorage(_app)
      _googleProvider = new GoogleAuthProvider()
      _googleProvider.setCustomParameters({ prompt: 'select_account' })

      if (process.env.NEXT_PUBLIC_USE_FIREBASE_EMULATOR === '1') {
        connectAuthEmulator(_auth, 'http://localhost:9099')
        connectStorageEmulator(_storage, 'localhost', 9199)
        console.log('[firebase] Connected to emulators')
      }
    } catch (e) {
      console.error('[firebase] Initialization failed:', e)
    }
  }
}

export const app = _app
export const auth = _auth
export const storage = _storage
export const googleProvider = _googleProvider

export async function getFirebaseToken(forceRefresh = false): Promise<string | null> {
  if (!_auth?.currentUser) return null
  try {
    return await _auth.currentUser.getIdToken(forceRefresh)
  } catch {
    return null
  }
}

export async function uploadToStorage(
  path: string,
  file: File,
  onProgress?: (percent: number) => void
): Promise<string> {
  if (!_storage) throw new Error('Firebase Storage not initialized')

  const { ref, uploadBytesResumable, getDownloadURL } = await import('firebase/storage')
  const storageRef = ref(_storage, path)
  const task = uploadBytesResumable(storageRef, file)

  return new Promise((resolve, reject) => {
    task.on(
      'state_changed',
      (snapshot) => {
        const pct = (snapshot.bytesTransferred / snapshot.totalBytes) * 100
        onProgress?.(Math.round(pct))
      },
      reject,
      async () => {
        const url = await getDownloadURL(task.snapshot.ref)
        resolve(url)
      }
    )
  })
}

export function getStorageRef(path: string) {
  if (!_storage) throw new Error('Firebase Storage not initialized')
  const { ref } = require('firebase/storage')
  return ref(_storage, path)
}

export { type User }
export type { FirebaseApp, Auth, FirebaseStorage, GoogleAuthProvider }
