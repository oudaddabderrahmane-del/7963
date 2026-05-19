const URL_PATTERN = /^https?:\/\/.+/i
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const PHONE_PATTERN = /^\+?[\d\s\-()]{7,15}$/
const USERNAME_PATTERN = /^[a-zA-Z0-9_]{3,30}$/
const DISPLAY_NAME_PATTERN = /^[a-zA-Z0-9 _-]{2,50}$/
const BIO_MAX_LENGTH = 500
const PASSWORD_MIN_LENGTH = 8
const PASSWORD_PATTERN = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]).{8,}$/

export interface ValidationResult {
  valid: boolean
  error?: string
}

export function validateEmail(email: string): ValidationResult {
  if (!email) return { valid: false, error: 'Email is required' }
  if (!EMAIL_PATTERN.test(email)) return { valid: false, error: 'Invalid email format' }
  return { valid: true }
}

export function validatePassword(password: string): ValidationResult {
  if (!password) return { valid: false, error: 'Password is required' }
  if (password.length < PASSWORD_MIN_LENGTH) return { valid: false, error: `Password must be at least ${PASSWORD_MIN_LENGTH} characters` }
  if (!PASSWORD_PATTERN.test(password)) return { valid: false, error: 'Password must contain uppercase, lowercase, number, and special character' }
  return { valid: true }
}

export function validateUsername(username: string): ValidationResult {
  if (!username) return { valid: false, error: 'Username is required' }
  if (!USERNAME_PATTERN.test(username)) return { valid: false, error: 'Username must be 3-30 characters with only letters, numbers, underscores' }
  return { valid: true }
}

export function validateDisplayName(name: string): ValidationResult {
  if (!name) return { valid: false, error: 'Display name is required' }
  if (!DISPLAY_NAME_PATTERN.test(name)) return { valid: false, error: 'Display name must be 2-50 characters' }
  return { valid: true }
}

export function validateBio(bio: string): ValidationResult {
  if (bio && bio.length > BIO_MAX_LENGTH) return { valid: false, error: `Bio must be under ${BIO_MAX_LENGTH} characters` }
  return { valid: true }
}

export function validatePhone(phone: string): ValidationResult {
  if (!phone) return { valid: false, error: 'Phone number is required' }
  if (!PHONE_PATTERN.test(phone)) return { valid: false, error: 'Invalid phone number format' }
  return { valid: true }
}

export function validateUrl(url: string): ValidationResult {
  if (!url) return { valid: false, error: 'URL is required' }
  if (!URL_PATTERN.test(url)) return { valid: false, error: 'Invalid URL format' }
  try { new URL(url); return { valid: true } }
  catch { return { valid: false, error: 'Invalid URL' } }
}

export function sanitizeHtml(input: string): string {
  return input
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
}

export function sanitizeFilename(filename: string): string {
  return filename.replace(/[<>:"/\\|?*\x00-\x1f]/g, '_').substring(0, 255)
}
