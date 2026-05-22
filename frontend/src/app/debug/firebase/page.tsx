'use client'

import { useEffect, useState } from 'react'
import { runFirebaseDiagnostic, testStorageUpload, type DiagnosticResult } from '@/lib/firebase-test'
import { useAuth } from '@/contexts/AuthContext'
import { checkFirebaseConfig } from '@/lib/firebase'

export default function FirebaseDebugPage() {
  const { user, signInWithGoogle } = useAuth()
  const [diag, setDiag] = useState<DiagnosticResult | null>(null)
  const [testResult, setTestResult] = useState<string | null>(null)
  const [testError, setTestError] = useState<string | null>(null)

  useEffect(() => { runFirebaseDiagnostic().then(setDiag) }, [])

  const runTest = async () => {
    setTestResult(null)
    setTestError(null)
    try {
      const url = await testStorageUpload()
      setTestResult(url)
    } catch (e: any) {
      setTestError(e?.message || 'Unknown error')
    }
  }

  const cfg = checkFirebaseConfig()

  const Row = ({ label, value, ok }: { label: string; value: string; ok: boolean }) => (
    <div className="flex justify-between py-1.5 text-sm">
      <span className="text-[#8F8F8F]">{label}</span>
      <span className={ok ? 'text-green-400' : 'text-red-400'}>{value}</span>
    </div>
  )

  return (
    <div className="min-h-screen bg-[#090909] text-[#EAEAEA] p-8">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-2xl font-bold mb-6">Firebase Diagnostic</h1>

        <section className="mb-6 p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-[#8F8F8F] mb-3">Status</h2>
          <div className="space-y-2">
            <Row label="API Key" value={cfg.apiKey ? cfg.apiKey + ' (present)' : 'MISSING'} ok={!!cfg.apiKey} />
            <Row label="Project ID" value={cfg.projectId || 'MISSING'} ok={!!cfg.projectId} />
            <Row label="Configured" value={cfg.configured ? 'Yes' : 'No'} ok={cfg.configured} />
            <Row label="Auth Ready" value={cfg.authReady ? 'Yes' : 'No'} ok={cfg.authReady} />
            <Row label="Storage Ready" value={cfg.storageReady ? 'Yes' : 'No'} ok={cfg.storageReady} />
            <Row label="Signed In" value={user ? (user.email || 'Yes') : 'No'} ok={!!user} />
            <Row label="Token OK" value={diag?.tokenOk ? 'Yes' : 'N/A'} ok={!!diag?.tokenOk} />
          </div>
        </section>

        {diag && diag.errors.length > 0 && (
          <section className="mb-6 p-4 rounded-xl bg-red-500/5 border border-red-500/10">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-red-400 mb-3">Issues</h2>
            <ul className="space-y-1">
              {diag.errors.map((err, i) => (
                <li key={i} className="text-sm text-red-300 flex items-start gap-2">
                  <span className="mt-0.5 shrink-0">•</span>
                  <span>{err}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        <div className="flex flex-wrap gap-3 mb-6">
          {!user && (
            <button onClick={signInWithGoogle} className="px-4 py-2 rounded-xl bg-white/10 text-sm hover:bg-white/15 transition-colors">
              Sign In to Test
            </button>
          )}
          {user && (
            <button onClick={runTest} className="px-4 py-2 rounded-xl bg-white/10 text-sm hover:bg-white/15 transition-colors">
              Test Storage Upload
            </button>
          )}
          <button onClick={() => runFirebaseDiagnostic().then(setDiag)} className="px-4 py-2 rounded-xl bg-white/5 text-sm text-[#8F8F8F] hover:bg-white/10 transition-colors">
            Refresh
          </button>
        </div>

        {testResult && (
          <section className="mb-6 p-4 rounded-xl bg-green-500/5 border border-green-500/10">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-green-400 mb-2">Upload Test Passed</h2>
            <p className="text-xs text-green-300 break-all">{testResult}</p>
          </section>
        )}
        {testError && (
          <section className="mb-6 p-4 rounded-xl bg-red-500/5 border border-red-500/10">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-red-400 mb-2">Upload Test Failed</h2>
            <p className="text-xs text-red-300">{testError}</p>
          </section>
        )}
      </div>
    </div>
  )
}
