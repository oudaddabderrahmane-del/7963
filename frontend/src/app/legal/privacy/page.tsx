import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Privacy Policy - 7963',
}

const SECTIONS = [
  { title: 'Information We Collect', content: 'We collect information you provide when creating an account, posting content, and interacting with the platform. This includes your name, email address, profile information, and any content you upload. We also collect usage data such as pages visited, features used, and interactions with other users.' },
  { title: 'How We Use Your Information', content: 'We use your information to operate and improve the platform, personalize your experience, process transactions, communicate with you, enforce our policies, and comply with legal obligations. We may use AI to analyze content for moderation and recommendations.' },
  { title: 'Information Sharing', content: 'We do not sell your personal information. We may share information with service providers who help us operate the platform, with law enforcement when required by law, or with your consent. Your public profile and content are visible to other users.' },
  { title: 'Cookies', content: 'We use cookies and similar technologies to improve your experience, remember your preferences, and analyze usage. You can control cookies through your browser settings. See our Cookie Policy for more details.' },
  { title: 'Data Retention', content: 'We retain your information for as long as your account is active or as needed to provide services. When you delete your account, we delete your personal information within 30 days, except where retention is required by law.' },
  { title: 'Your Rights', content: 'You have the right to access, correct, or delete your personal data. You can export your data from your account settings. You may object to or restrict certain processing activities. Contact us to exercise your rights.' },
  { title: 'GDPR (European Users)', content: 'If you are in the European Economic Area, you have additional rights under GDPR. We process your data based on consent, contract necessity, or legitimate interests. You may lodge a complaint with your local data protection authority.' },
  { title: 'Contact', content: 'For privacy-related inquiries, contact us at privacy@7963.com. Our data protection officer can be reached at dpo@7963.com. We will respond to your request within 30 days.' },
]

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4 sm:px-8">
        <a href="/legal" className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6 inline-block">← Legal</a>
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Privacy Policy</h1>
        <p className="text-[#8F8F8F] text-sm mb-2">Last updated: January 2026</p>
        <p className="text-[#8F8F8F] text-sm mb-10">Your privacy is important to us.</p>

        <div className="space-y-8">
          {SECTIONS.map(s => (
            <div key={s.title}>
              <h2 className="text-lg font-semibold text-[#EAEAEA] mb-3">{s.title}</h2>
              <p className="text-sm text-[#8F8F8F] leading-relaxed">{s.content}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
