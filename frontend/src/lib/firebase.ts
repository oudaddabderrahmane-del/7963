import { initializeApp, getApps, getApp } from 'firebase/app'
import { getAuth, GoogleAuthProvider, type Auth } from 'firebase/auth'

const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
}

let _auth: Auth | null = null
let _googleProvider: GoogleAuthProvider | null = null

if (typeof window !== 'undefined') {
  try {
    const app = getApps().length ? getApp() : initializeApp(firebaseConfig)
    _auth = getAuth(app)
    _googleProvider = new GoogleAuthProvider()
  } catch (e) {
    console.error('Firebase init error:', e)
  }
}

export const auth = _auth
export const googleProvider = _googleProvider
