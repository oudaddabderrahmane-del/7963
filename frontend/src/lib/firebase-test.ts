'use client'

import { checkFirebaseConfig, getFirebaseToken, auth } from '@/lib/firebase'

export interface DiagnosticResult {
  configured: boolean
  authReady: boolean
  storageReady: boolean
  signedIn: boolean
  userId: string | null
  email: string | null
  tokenOk: boolean
  apiKeyPreview: string | undefined
  projectId: string | undefined
  errors: string[]
}

export async function runFirebaseDiagnostic(): Promise<DiagnosticResult> {
  const errors: string[] = []
  const cfg = checkFirebaseConfig()

  if (!cfg.configured) {
    errors.push(
      'Firebase not configured — missing env vars. ' +
      'If deploying on Cloudflare Pages, go to Settings → Environment Variables and add all NEXT_PUBLIC_FIREBASE_* vars. ' +
      'Then redeploy.'
    )
  }
  if (!cfg.authReady) errors.push('Firebase Auth failed to initialize')
  if (!cfg.storageReady) errors.push('Firebase Storage failed to initialize')

  let tokenOk = false
  if (auth?.currentUser) {
    try {
      const t = await getFirebaseToken()
      tokenOk = !!t
    } catch {
      tokenOk = false
    }
  }

  return {
    configured: cfg.configured,
    authReady: cfg.authReady,
    storageReady: cfg.storageReady,
    signedIn: !!auth?.currentUser,
    userId: auth?.currentUser?.uid ?? null,
    email: auth?.currentUser?.email ?? null,
    tokenOk,
    apiKeyPreview: cfg.apiKey,
    projectId: cfg.projectId,
    errors,
  }
}

export async function testStorageUpload(): Promise<string> {
  const cfg = checkFirebaseConfig()
  if (!cfg.storageReady) throw new Error('Storage not initialized')
  if (!auth?.currentUser) throw new Error('Must be signed in first')

  const { uploadFile } = await import('@/lib/firebase')
  const blob = new Blob(['firebase-test-' + Date.now()], { type: 'text/plain' })
  const file = new File([blob], `test-${Date.now()}.txt`, { type: 'text/plain' })
  const path = `uploads/test/${auth.currentUser.uid}/${file.name}`
  const url = await uploadFile(path, file)
  return url
}
