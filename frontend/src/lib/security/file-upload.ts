export interface FileValidationResult {
  valid: boolean
  error?: string
}

const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/avif', 'image/gif', 'image/svg+xml']
const ALLOWED_VIDEO_TYPES = ['video/mp4', 'video/webm', 'video/ogg', 'video/quicktime']
const ALLOWED_AUDIO_TYPES = ['audio/mpeg', 'audio/ogg', 'audio/wav', 'audio/webm']
const ALLOWED_DOCUMENT_TYPES = [
  'application/pdf',
  'application/msword',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'text/plain',
  'text/csv',
]
const MAX_IMAGE_SIZE = 10 * 1024 * 1024
const MAX_VIDEO_SIZE = 2 * 1024 * 1024 * 1024
const MAX_AUDIO_SIZE = 50 * 1024 * 1024
const MAX_DOCUMENT_SIZE = 20 * 1024 * 1024

const MALICIOUS_EXTENSIONS = /\.(exe|bat|cmd|com|msi|scr|ps1|vbs|dll|sys|bin|sh|bash|zsh)$/i
const MALICIOUS_CONTENT_PATTERNS = [
  /<script[\s>]/i,
  /javascript:/i,
  /data:\s*text\/html/i,
  /php:/i,
]

export function validateFileUpload(
  file: File,
  type: 'image' | 'video' | 'audio' | 'document' | 'cv' | 'avatar'
): FileValidationResult {
  if (MALICIOUS_EXTENSIONS.test(file.name)) {
    return { valid: false, error: 'File type not allowed' }
  }

  const allowedTypes = {
    image: ALLOWED_IMAGE_TYPES,
    video: ALLOWED_VIDEO_TYPES,
    audio: ALLOWED_AUDIO_TYPES,
    document: ALLOWED_DOCUMENT_TYPES,
    cv: ALLOWED_DOCUMENT_TYPES,
    avatar: ALLOWED_IMAGE_TYPES,
  }

  const maxSizes = {
    image: MAX_IMAGE_SIZE,
    video: MAX_VIDEO_SIZE,
    audio: MAX_AUDIO_SIZE,
    document: MAX_DOCUMENT_SIZE,
    cv: MAX_DOCUMENT_SIZE,
    avatar: MAX_IMAGE_SIZE,
  }

  if (!allowedTypes[type].includes(file.type)) {
    return { valid: false, error: `Invalid file type. Allowed: ${allowedTypes[type].join(', ')}` }
  }

  if (file.size > maxSizes[type]) {
    const mb = maxSizes[type] / (1024 * 1024)
    return { valid: false, error: `File too large. Maximum size: ${mb}MB` }
  }

  if (file.size === 0) {
    return { valid: false, error: 'File is empty' }
  }

  return { valid: true }
}

export function scanFileContent(file: File): Promise<FileValidationResult> {
  return new Promise((resolve) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target?.result as string
      if (!text) return resolve({ valid: true })
      for (const pattern of MALICIOUS_CONTENT_PATTERNS) {
        if (pattern.test(text)) {
          return resolve({ valid: false, error: 'File contains potentially malicious content' })
        }
      }
      resolve({ valid: true })
    }
    reader.onerror = () => resolve({ valid: true })
    reader.readAsText(file.slice(0, 4096))
  })
}
