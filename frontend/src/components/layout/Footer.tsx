import Link from 'next/link'

const FOOTER_SECTIONS = [
  {
    title: 'Platform',
    links: ['Feed', 'Shorts', 'Streaming', 'Vehicles', 'Motorsport', 'Profiles'],
  },
  {
    title: 'Resources',
    links: ['Engineering Hub', 'AI Analytics', 'Telemetry', 'API Docs', 'Import Data', 'Sim Racing'],
  },
  {
    title: 'Company',
    links: ['About', 'Careers', 'Brand', 'Press', 'Partners', 'Contact'],
  },
  {
    title: 'Legal',
    links: ['Privacy Policy', 'Terms of Service', 'Cookie Policy', 'GDPR', 'Community Guidelines', 'Safety'],
  },
]

export default function Footer() {
  return (
    <footer className="relative bg-black border-t border-white/[0.06]">
      <div className="max-w-[1440px] mx-auto px-6 py-16 relative">
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8 mb-12">
          <div className="col-span-2 md:col-span-4 lg:col-span-1">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8">
                <svg viewBox="0 0 100 100" className="w-full h-full">
                  <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" />
                </svg>
              </div>
              <span className="text-xl font-black tracking-tighter text-white">7963</span>
            </Link>
            <p className="text-xs text-white/25 leading-relaxed max-w-xs">
              The future of motion. Connecting motorsport, engineering, AI, and performance culture worldwide.
            </p>
            <div className="flex gap-3 mt-4">
              {['TW', 'IG', 'YT', 'DC'].map((s) => (
                <span key={s} className="w-8 h-8 rounded-lg glass flex items-center justify-center text-[10px] text-white/25 hover:text-white/50 cursor-pointer transition-colors">{s}</span>
              ))}
            </div>
          </div>

          {FOOTER_SECTIONS.map((section) => (
            <div key={section.title}>
              <h4 className="text-[11px] font-semibold uppercase tracking-[0.15em] text-white/40 mb-4">{section.title}</h4>
              <ul className="space-y-2.5">
                {section.links.map((link) => (
                  <li key={link}>
                    <Link href="#" className="text-xs text-white/25 hover:text-white/50 transition-colors">
                      {link}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="divider mb-6" />

        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-[11px] text-white/15">
            &copy; 2025 7963. All rights reserved. Engineered with precision.
          </p>
          <div className="flex items-center gap-4">
            {['SYSTEM ONLINE', 'AI ACTIVE', 'ENCRYPTED'].map((s) => (
              <span key={s} className="text-[9px] text-white/[0.07] uppercase tracking-[0.2em]">{s}</span>
            ))}
          </div>
        </div>
      </div>
    </footer>
  )
}
