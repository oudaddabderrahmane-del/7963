import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Terms of Service - 7963',
}

const SECTIONS = [
  { title: 'Acceptance', content: 'By accessing or using 7963, you agree to be bound by these Terms of Service. If you do not agree, do not use the platform. These terms constitute a legally binding agreement between you and 7963.' },
  { title: 'Account Terms', content: 'You must be at least 13 years old to use 7963. You are responsible for maintaining the confidentiality of your account credentials. You must provide accurate and complete information when creating an account. You may not share your account with others.' },
  { title: 'Content', content: 'You retain ownership of content you post on 7963. By posting content, you grant us a non-exclusive, royalty-free, worldwide license to use, display, and distribute your content on the platform. You represent that you have the necessary rights to post your content.' },
  { title: 'Conduct', content: 'You agree not to post illegal, harmful, threatening, abusive, harassing, defamatory, or otherwise objectionable content. You may not impersonate others, spam the platform, or engage in any activity that disrupts the service.' },
  { title: 'Copyright', content: 'We respect intellectual property rights. If you believe your copyright has been infringed, please submit a DMCA notice. We may terminate accounts of repeat infringers.' },
  { title: 'Subscriptions', content: 'Some features require paid subscriptions. Subscription fees are billed in advance and are non-refundable except as required by law. We may change pricing with notice. Cancellation takes effect at the end of the current billing period.' },
  { title: 'Termination', content: 'We may terminate or suspend your account for violation of these terms, illegal activity, or at our discretion. You may delete your account at any time. Upon termination, your right to use the platform ceases immediately.' },
  { title: 'Limitation of Liability', content: '7963 is provided "as is" without warranties of any kind. We are not liable for damages arising from your use of the platform. Our total liability is limited to the amount you have paid us in the past 12 months.' },
]

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4 sm:px-8">
        <a href="/legal" className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6 inline-block">← Legal</a>
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Terms of Service</h1>
        <p className="text-[#8F8F8F] text-sm mb-2">Last updated: January 2026</p>
        <p className="text-[#8F8F8F] text-sm mb-10">Please read these terms carefully before using 7963.</p>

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
