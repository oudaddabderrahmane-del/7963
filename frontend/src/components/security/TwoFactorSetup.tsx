'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { generateBackupCodes, formatSecretKey, getTOTPURL, verifyTotp } from '@/lib/security/totp'
import { Shield, Copy, Check, Download, ArrowLeft } from 'lucide-react'

const MOCK_SECRET = 'JBSWY3DPEHPK3PXP'

export function TwoFactorSetup() {
  const [step, setStep] = useState<'intro' | 'qr' | 'verify' | 'backup' | 'done'>('intro')
  const [token, setToken] = useState('')
  const [backupCodes] = useState(generateBackupCodes())
  const [copiedCode, setCopiedCode] = useState<number | null>(null)
  const [allCopied, setAllCopied] = useState(false)
  const [error, setError] = useState('')

  const handleVerify = () => {
    setError('')
    if (token.length !== 6 || !verifyTotp(token, MOCK_SECRET)) {
      setError('Invalid code. Try again.')
      return
    }
    setStep('backup')
  }

  const copyCode = (code: string, index: number) => {
    navigator.clipboard.writeText(code)
    setCopiedCode(index)
    setTimeout(() => setCopiedCode(null), 2000)
  }

  const copyAllCodes = () => {
    navigator.clipboard.writeText(backupCodes.join('\n'))
    setAllCopied(true)
    setTimeout(() => setAllCopied(false), 3000)
  }

  const downloadCodes = () => {
    const blob = new Blob([backupCodes.join('\n')], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '7963-backup-codes.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="max-w-md mx-auto">
      <AnimatePresence mode="wait">
        {step === 'intro' && (
          <motion.div
            key="intro"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center space-y-6"
          >
            <div className="mx-auto w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center">
              <Shield className="w-8 h-8 text-[#EAEAEA]" />
            </div>
            <h2 className="text-xl font-semibold text-[#EAEAEA]">Two-Factor Authentication</h2>
            <p className="text-[#8F8F8F] text-sm leading-relaxed">
              Add an extra layer of security to your account. Once enabled, you will need both
              your password and a 6-digit code from your authenticator app to sign in.
            </p>
            <button
              onClick={() => setStep('qr')}
              className="w-full py-3 rounded-xl bg-white/10 hover:bg-white/15 text-[#EAEAEA] font-medium transition-colors"
            >
              Enable 2FA
            </button>
          </motion.div>
        )}

        {step === 'qr' && (
          <motion.div
            key="qr"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <button onClick={() => setStep('intro')} className="flex items-center gap-2 text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">
              <ArrowLeft className="w-4 h-4" /> Back
            </button>

            <div className="text-center space-y-4">
              <p className="text-sm text-[#8F8F8F]">Scan this QR code with your authenticator app</p>
              <div className="mx-auto w-48 h-48 rounded-2xl bg-white/5 flex items-center justify-center">
                <div className="w-40 h-40 bg-white rounded-xl flex items-center justify-center">
                  <div className="w-32 h-32 bg-black relative overflow-hidden">
                    {[...Array(8)].map((_, i) => (
                      <div key={i} className="absolute" style={{
                        top: `${(i % 4) * 25 + 5}%`,
                        left: `${Math.floor(i / 4) * 25 + 5}%`,
                        width: '18%',
                        height: '18%',
                        background: i % 2 === 0 ? '#000' : '#fff',
                        border: '1px solid #ccc',
                      }} />
                    ))}
                  </div>
                </div>
              </div>
              <p className="text-xs text-[#8F8F8F]">Or enter this key manually:</p>
              <div className="flex items-center justify-center gap-2">
                <code className="text-sm text-[#EAEAEA] bg-white/5 px-4 py-2 rounded-lg font-mono tracking-wider">
                  {formatSecretKey(MOCK_SECRET)}
                </code>
                <button
                  onClick={() => { navigator.clipboard.writeText(MOCK_SECRET); setCopiedCode(99); setTimeout(() => setCopiedCode(null), 2000) }}
                  className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                >
                  {copiedCode === 99 ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4 text-[#8F8F8F]" />}
                </button>
              </div>
              <button
                onClick={() => setStep('verify')}
                className="w-full py-3 rounded-xl bg-white/10 hover:bg-white/15 text-[#EAEAEA] font-medium transition-colors mt-4"
              >
                Next: Verify Code
              </button>
            </div>
          </motion.div>
        )}

        {step === 'verify' && (
          <motion.div
            key="verify"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <button onClick={() => setStep('qr')} className="flex items-center gap-2 text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">
              <ArrowLeft className="w-4 h-4" /> Back
            </button>

            <div className="text-center space-y-4">
              <p className="text-sm text-[#8F8F8F]">Enter the 6-digit code from your authenticator app</p>
              <input
                type="text"
                maxLength={6}
                value={token}
                onChange={(e) => { setToken(e.target.value.replace(/\D/g, '').slice(0, 6)); setError('') }}
                placeholder="000000"
                className="w-48 mx-auto text-center text-2xl tracking-[0.5em] font-mono bg-white/5 border border-white/10 rounded-xl px-4 py-4 text-[#EAEAEA] focus:outline-none focus:border-white/20"
              />
              {error && <p className="text-red-400 text-sm">{error}</p>}
              <button
                onClick={handleVerify}
                disabled={token.length !== 6}
                className="w-full py-3 rounded-xl bg-white/10 hover:bg-white/15 text-[#EAEAEA] font-medium transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
              >
                Verify
              </button>
            </div>
          </motion.div>
        )}

        {step === 'backup' && (
          <motion.div
            key="backup"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <div className="text-center space-y-2">
              <div className="mx-auto w-12 h-12 rounded-2xl bg-yellow-500/10 flex items-center justify-center">
                <Shield className="w-6 h-6 text-yellow-400" />
              </div>
              <h3 className="text-lg font-semibold text-[#EAEAEA]">Backup Codes</h3>
              <p className="text-sm text-[#8F8F8F]">Save these 10 codes somewhere safe. Each can be used once if you lose access to your authenticator.</p>
            </div>

            <div className="grid grid-cols-2 gap-2">
              {backupCodes.map((code, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between bg-white/5 rounded-lg px-3 py-2"
                >
                  <code className="text-sm text-[#EAEAEA] font-mono">{code}</code>
                  <button
                    onClick={() => copyCode(code, i)}
                    className="p-1 rounded hover:bg-white/5 transition-colors"
                  >
                    {copiedCode === i ? <Check className="w-3.5 h-3.5 text-green-400" /> : <Copy className="w-3.5 h-3.5 text-[#8F8F8F]" />}
                  </button>
                </div>
              ))}
            </div>

            <div className="flex gap-3">
              <button onClick={copyAllCodes} className="flex-1 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 text-[#EAEAEA] text-sm font-medium transition-colors flex items-center justify-center gap-2">
                {allCopied ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4" />}
                {allCopied ? 'Copied!' : 'Copy All'}
              </button>
              <button onClick={downloadCodes} className="flex-1 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 text-[#EAEAEA] text-sm font-medium transition-colors flex items-center justify-center gap-2">
                <Download className="w-4 h-4" /> Download
              </button>
            </div>

            <button
              onClick={() => setStep('done')}
              className="w-full py-3 rounded-xl bg-white/10 hover:bg-white/15 text-[#EAEAEA] font-medium transition-colors"
            >
              I&apos;ve Saved My Codes — Done
            </button>
          </motion.div>
        )}

        {step === 'done' && (
          <motion.div
            key="done"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-center space-y-4"
          >
            <div className="mx-auto w-16 h-16 rounded-2xl bg-green-500/10 flex items-center justify-center">
              <Shield className="w-8 h-8 text-green-400" />
            </div>
            <h3 className="text-xl font-semibold text-[#EAEAEA]">2FA Enabled</h3>
            <p className="text-sm text-[#8F8F8F]">Your account is now protected with two-factor authentication.</p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
