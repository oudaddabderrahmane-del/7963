const LOGIN_ATTEMPTS_KEY = 'login_attempts'
const RESEND_ATTEMPTS_KEY = 'resend_attempts'
const MAX_LOGIN_ATTEMPTS = 5
const MAX_RESEND_ATTEMPTS = 3
const LOCKOUT_DURATION_MS = 15 * 60 * 1000
const RESEND_COOLDOWN_MS = 60 * 1000

export interface RateLimitState {
  count: number
  firstAttempt: number
  lockedUntil: number | null
}

function getState(key: string): RateLimitState | null {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

function setState(key: string, state: RateLimitState) {
  localStorage.setItem(key, JSON.stringify(state))
}

function clearState(key: string) {
  localStorage.removeItem(key)
}

export function checkLoginRateLimit(): { allowed: boolean; remaining: number; lockedUntil: number | null } {
  const state = getState(LOGIN_ATTEMPTS_KEY)
  if (!state) return { allowed: true, remaining: MAX_LOGIN_ATTEMPTS, lockedUntil: null }

  if (state.lockedUntil && Date.now() < state.lockedUntil) {
    return { allowed: false, remaining: 0, lockedUntil: state.lockedUntil }
  }

  if (state.lockedUntil && Date.now() >= state.lockedUntil) {
    clearState(LOGIN_ATTEMPTS_KEY)
    return { allowed: true, remaining: MAX_LOGIN_ATTEMPTS, lockedUntil: null }
  }

  if (state.count >= MAX_LOGIN_ATTEMPTS) {
    const lockedUntil = Date.now() + LOCKOUT_DURATION_MS
    setState(LOGIN_ATTEMPTS_KEY, { ...state, lockedUntil })
    return { allowed: false, remaining: 0, lockedUntil }
  }

  return { allowed: true, remaining: MAX_LOGIN_ATTEMPTS - state.count, lockedUntil: null }
}

export function recordLoginAttempt() {
  const state = getState(LOGIN_ATTEMPTS_KEY)
  const now = Date.now()
  if (!state || now - state.firstAttempt > LOCKOUT_DURATION_MS) {
    setState(LOGIN_ATTEMPTS_KEY, { count: 1, firstAttempt: now, lockedUntil: null })
  } else {
    setState(LOGIN_ATTEMPTS_KEY, { ...state, count: state.count + 1 })
  }
}

export function resetLoginAttempts() {
  clearState(LOGIN_ATTEMPTS_KEY)
}

export function checkResendRateLimit(): { allowed: boolean; cooldownRemaining: number } {
  const state = getState(RESEND_ATTEMPTS_KEY)
  if (!state) return { allowed: true, cooldownRemaining: 0 }

  if (state.count >= MAX_RESEND_ATTEMPTS) {
    const elapsed = Date.now() - state.firstAttempt
    if (elapsed < LOCKOUT_DURATION_MS) {
      return { allowed: false, cooldownRemaining: LOCKOUT_DURATION_MS - elapsed }
    }
    clearState(RESEND_ATTEMPTS_KEY)
    return { allowed: true, cooldownRemaining: 0 }
  }

  const elapsed = Date.now() - state.firstAttempt
  if (elapsed < RESEND_COOLDOWN_MS) {
    return { allowed: false, cooldownRemaining: RESEND_COOLDOWN_MS - elapsed }
  }

  return { allowed: true, cooldownRemaining: 0 }
}

export function recordResendAttempt() {
  const state = getState(RESEND_ATTEMPTS_KEY)
  const now = Date.now()
  if (!state) {
    setState(RESEND_ATTEMPTS_KEY, { count: 1, firstAttempt: now, lockedUntil: null })
  } else {
    setState(RESEND_ATTEMPTS_KEY, { ...state, count: state.count + 1 })
  }
}
