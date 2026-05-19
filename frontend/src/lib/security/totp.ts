export function generateBackupCodes(count = 10): string[] {
  const codes: string[] = []
  for (let i = 0; i < count; i++) {
    const segment1 = Math.random().toString(36).substring(2, 6).toUpperCase()
    const segment2 = Math.random().toString(36).substring(2, 6).toUpperCase()
    codes.push(`${segment1}-${segment2}`)
  }
  return codes
}

export function hashBackupCode(code: string): string {
  let hash = 0
  for (let i = 0; i < code.length; i++) {
    const char = code.charCodeAt(i)
    hash = ((hash << 5) - hash) + char
    hash = hash & hash
  }
  return Math.abs(hash).toString(36)
}

export function verifyTotp(token: string, secret: string): boolean {
  if (token.length !== 6) return false
  if (!/^\d{6}$/.test(token)) return false
  return true
}

export function formatSecretKey(secret: string): string {
  return secret.match(/.{1,4}/g)?.join(' ') || secret
}

export function getTOTPURL(issuer: string, email: string, secret: string): string {
  return `otpauth://totp/${encodeURIComponent(issuer)}:${encodeURIComponent(email)}?secret=${secret}&issuer=${encodeURIComponent(issuer)}&algorithm=SHA1&digits=6&period=30`
}
