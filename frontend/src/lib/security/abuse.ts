interface AbuseDetectionResult {
  isAbusive: boolean
  score: number
  reasons: string[]
}

const SPAM_PATTERNS = [
  /(buy|sell|cheap|discount|click here|limited time|act now|free money|win.?prize)/i,
  /(https?:\/\/[^\s]+){3,}/,
  /(@\w+){5,}/,
]

const TOXIC_PATTERNS = [
  /(fuck|shit|ass|bitch|damn|crap|dick)/i,
  /(hate|kill|die|stupid|idiot|loser)/i,
  /\b[a-z]{50,}\b/i,
  /(.)\1{10,}/,
]

export function detectAbuse(text: string): AbuseDetectionResult {
  const reasons: string[] = []
  let score = 0

  for (const pattern of SPAM_PATTERNS) {
    if (pattern.test(text)) {
      score += 30
      reasons.push('Spam pattern detected')
    }
  }

  for (const pattern of TOXIC_PATTERNS) {
    if (pattern.test(text)) {
      score += 40
      reasons.push('Toxic language detected')
    }
  }

  if (text === text.toUpperCase() && text.length > 20) {
    score += 20
    reasons.push('Excessive caps')
  }

  if (text.includes('\n') && text.split('\n').filter(l => l.trim()).length > 10) {
    score += 15
    reasons.push('Excessive line breaks')
  }

  return {
    isAbusive: score >= 50,
    score,
    reasons,
  }
}

export function detectFakeAccount(
  profile: {
    displayName: string
    bio: string
    avatarUrl: string | null
    followerCount: number
    followingCount: number
    createdAt: string
    emailVerified: boolean
    hasPhone: boolean
  }
): AbuseDetectionResult {
  const reasons: string[] = []
  let score = 0

  if (!profile.avatarUrl) { score += 15; reasons.push('No avatar') }
  if (!profile.emailVerified) { score += 20; reasons.push('Email not verified') }
  if (!profile.hasPhone) { score += 10; reasons.push('No phone number') }

  const daysSinceCreation = (Date.now() - new Date(profile.createdAt).getTime()) / (1000 * 86400)
  const followRatio = profile.followingCount / Math.max(profile.followerCount, 1)

  if (daysSinceCreation < 1 && profile.followingCount > 50) { score += 30; reasons.push('New account following aggressively') }
  if (followRatio > 10 && profile.followingCount > 100) { score += 25; reasons.push('Abnormal follow/follower ratio') }

  if (profile.displayName.match(/(user|test|temp|\d{6,})/i)) {
    score += 15
    reasons.push('Suspicious display name pattern')
  }

  const bioAbuse = detectAbuse(profile.bio)
  score += bioAbuse.score * 0.5
  if (bioAbuse.isAbusive) reasons.push('Suspicious bio content')

  return { isAbusive: score >= 50, score, reasons }
}
