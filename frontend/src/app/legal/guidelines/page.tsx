import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Community Guidelines - 7963',
}

const RULES = [
  { title: 'Respect Others', description: 'Treat everyone with respect. Harassment, bullying, hate speech, and targeted attacks will not be tolerated. Disagree respectfully and report harmful behavior.', example: '✓ Constructive criticism  ✗ Personal attacks or threats' },
  { title: 'Safety First', description: 'Do not post content that encourages dangerous or illegal activities. This includes reckless driving, stunts that endanger people, or instructions for harmful acts.', example: '✓ Track day videos  ✗ Street racing footage' },
  { title: 'Original Content', description: 'Only post content you own or have permission to share. Plagiarism and re-uploading others\' work without credit is prohibited.', example: '✓ Your own riding footage  ✗ Reposting without attribution' },
  { title: 'No Spam', description: 'Do not spam the platform with repetitive content, excessive self-promotion, or misleading links. Quality over quantity.', example: '✓ Meaningful contributions  ✗ Repeated promotional posts' },
  { title: 'No Violence or Gore', description: 'Do not post graphic violence, gore, or content that glorifies harm to people or animals.', example: '✓ Crash analysis for education  ✗ Graphic accident footage' },
  { title: 'Hate Speech', description: 'Content that promotes or incites hatred against individuals or groups based on race, ethnicity, religion, gender, sexual orientation, or disability is strictly prohibited.', example: '✓ Inclusive discussions  ✗ Discriminatory language' },
  { title: 'Nudity and Sexual Content', description: 'Sexually explicit content is not allowed. Keep the platform safe and appropriate for all ages.', example: '✓ Racing suits and gear  ✗ Explicit imagery' },
  { title: 'Illegal Activities', description: 'Do not use 7963 to facilitate or promote illegal activities, including drug use, theft, fraud, or trafficking.', example: '✓ Legal track days  ✗ Street takeovers' },
]

export default function GuidelinesPage() {
  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4 sm:px-8">
        <a href="/legal" className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6 inline-block">← Legal</a>
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-2">Community Guidelines</h1>
        <p className="text-[#8F8F8F] text-sm mb-2">Last updated: January 2026</p>
        <p className="text-[#8F8F8F] text-sm mb-10">Our rules keep the 7963 community safe, respectful, and focused on motorsport.</p>

        <div className="space-y-6">
          {RULES.map(rule => (
            <div key={rule.title} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6">
              <h2 className="text-lg font-semibold text-[#EAEAEA] mb-2">{rule.title}</h2>
              <p className="text-sm text-[#8F8F8F] leading-relaxed mb-3">{rule.description}</p>
              <div className="bg-white/[0.03] rounded-xl p-3">
                <p className="text-xs text-[#8F8F8F] font-mono">{rule.example}</p>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-10 p-6 bg-[#111111] border border-white/[0.08] rounded-2xl text-center">
          <p className="text-sm text-[#8F8F8F] mb-2">Violations may result in content removal, account suspension, or termination.</p>
          <p className="text-sm text-[#8F8F8F]">Report violations via the report button on any content or user profile.</p>
        </div>
      </div>
    </div>
  )
}
