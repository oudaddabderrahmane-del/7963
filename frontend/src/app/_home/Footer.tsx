import Link from 'next/link'

const SECTIONS = [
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
    <footer style={{ borderTop: '1px solid rgba(255,255,255,0.06)', backgroundColor: '#090909' }}>
      <div className="max-w-[1440px] mx-auto px-6 py-16">
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8 mb-12">
          <div className="col-span-2 md:col-span-4 lg:col-span-1">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <svg width="28" height="28" viewBox="0 0 100 100">
                <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#EAEAEA" />
              </svg>
              <span className="text-xl font-black tracking-tighter" style={{ color: '#EAEAEA' }}>7963</span>
            </Link>
            <p className="text-xs leading-relaxed max-w-xs" style={{ color: 'rgba(255,255,255,0.2)' }}>
              The future of motion. Connecting motorsport, engineering, AI, and performance culture worldwide.
            </p>
            <div className="flex gap-3 mt-4">
              {['TW', 'IG', 'YT', 'DC'].map(s => (
                <span key={s}
                  className="w-8 h-8 rounded-lg flex items-center justify-center text-[10px] transition-colors cursor-pointer"
                  style={{ color: 'rgba(255,255,255,0.2)', border: '1px solid rgba(255,255,255,0.06)', backgroundColor: 'rgba(255,255,255,0.02)' }}
                >
                  {s}
                </span>
              ))}
            </div>
          </div>

          {SECTIONS.map(section => (
            <div key={section.title}>
              <h4 className="text-[11px] font-semibold uppercase tracking-wider mb-4" style={{ color: 'rgba(255,255,255,0.3)' }}>{section.title}</h4>
              <ul className="space-y-2.5">
                {section.links.map(link => (
                  <li key={link}>
                    <Link href="#" className="text-xs transition-colors" style={{ color: 'rgba(255,255,255,0.2)' }}>
                      {link}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div style={{ height: 1, backgroundColor: 'rgba(255,255,255,0.04)', marginBottom: 24 }} />

        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-[11px]" style={{ color: 'rgba(255,255,255,0.12)' }}>
            &copy; 2025 7963. All rights reserved. Engineered with precision.
          </p>
          <div className="flex items-center gap-4">
            {['SYSTEM ONLINE', 'AI ACTIVE', 'ENCRYPTED'].map(s => (
              <span key={s} className="text-[9px] uppercase tracking-widest" style={{ color: 'rgba(255,255,255,0.06)' }}>
                {s}
              </span>
            ))}
          </div>
        </div>
      </div>
    </footer>
  )
}
