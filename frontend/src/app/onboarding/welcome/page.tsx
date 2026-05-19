'use client'

import { motion } from 'framer-motion'
import { useRouter } from 'next/navigation'

const VALUE_PROPS = [
  { icon: '🏍️', title: 'Connect with riders' },
  { icon: '❤️', title: 'Share your passion' },
  { icon: '🚗', title: 'Discover vehicles' },
  { icon: '📡', title: 'Go live' },
]

export default function WelcomePage() {
  const router = useRouter()

  return (
    <div className="text-center">
      <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.5 }}>
        <div className="text-5xl mb-6">🏁</div>
        <h1 className="text-4xl font-bold text-[#EAEAEA] tracking-tight mb-3">7963</h1>
        <p className="text-[#8F8F8F] text-lg mb-10">Welcome to the world&apos;s motorsport platform</p>
      </motion.div>

      <motion.div
        className="grid grid-cols-2 gap-4 mb-10"
        initial="hidden"
        animate="visible"
        variants={{ visible: { transition: { staggerChildren: 0.1 } } }}
      >
        {VALUE_PROPS.map((vp, i) => (
          <motion.div
            key={i}
            variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } }}
            className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5 text-center"
          >
            <span className="text-2xl mb-2 block">{vp.icon}</span>
            <p className="text-sm text-[#EAEAEA] font-medium">{vp.title}</p>
          </motion.div>
        ))}
      </motion.div>

      <motion.button
        onClick={() => router.push('/onboarding/profile')}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="w-full px-6 py-3.5 text-sm font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all"
      >
        Get Started
      </motion.button>
    </div>
  )
}
