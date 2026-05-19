'use client'

import { usePathname } from 'next/navigation'

const STEPS = [
  { path: '/onboarding/welcome', label: 'Welcome', step: 1 },
  { path: '/onboarding/profile', label: 'Profile', step: 2 },
  { path: '/onboarding/interests', label: 'Interests', step: 3 },
  { path: '/onboarding/invite', label: 'Invite', step: 4 },
]

export default function OnboardingLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const currentStep = STEPS.find(s => pathname === s.path)?.step || 1

  return (
    <div className="min-h-screen bg-[#090909] flex flex-col">
      <div className="w-full max-w-2xl mx-auto px-6 pt-10 pb-6">
        <div className="flex items-center justify-between">
          {STEPS.map(s => (
            <div key={s.step} className="flex items-center flex-1">
              <div className="flex items-center gap-2">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold transition-all ${
                  s.step <= currentStep ? 'bg-[#EAEAEA] text-[#090909]' : 'bg-white/[0.06] text-[#8F8F8F]'
                }`}>
                  {s.step}
                </div>
                <span className={`text-xs font-medium hidden sm:block ${s.step <= currentStep ? 'text-[#EAEAEA]' : 'text-[#8F8F8F]'}`}>
                  {s.label}
                </span>
              </div>
              {s.step < 4 && (
                <div className={`flex-1 h-px mx-3 ${s.step < currentStep ? 'bg-[#EAEAEA]' : 'bg-white/[0.08]'}`} />
              )}
            </div>
          ))}
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center px-6 pb-20">
        <div className="w-full max-w-lg">
          {children}
        </div>
      </div>
    </div>
  )
}
