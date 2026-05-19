'use client'

import Link from 'next/link'
import { motion } from 'framer-motion'
import type { Job } from '@/lib/api/jobs'

interface JobCardProps {
  job: Job
  index?: number
}

const typeColors: Record<string, string> = {
  'full-time': 'bg-white/10 text-[#EAEAEA]',
  'part-time': 'bg-white/5 text-[#8F8F8F]',
  contract: 'bg-white/5 text-[#8F8F8F]',
  seasonal: 'bg-white/5 text-[#8F8F8F]',
}

export default function JobCard({ job, index = 0 }: JobCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05, duration: 0.3 }}
    >
      <Link href={`/jobs/${job.id}`}>
        <div className="bg-[#111111] border border-white/10 rounded-2xl p-5 hover:border-white/20 transition-all hover:-translate-y-0.5">
          {job.featured && (
            <span className="inline-block px-2 py-0.5 rounded-full text-[10px] font-medium bg-white text-black mb-3 uppercase tracking-wider">
              Featured
            </span>
          )}

          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-black border border-white/5 flex items-center justify-center shrink-0 text-lg text-[#EAEAEA] font-bold">
              {job.company.charAt(0)}
            </div>

            <div className="flex-1 min-w-0">
              <h3 className="text-base font-semibold text-[#EAEAEA] truncate">{job.title}</h3>
              <p className="text-sm text-[#8F8F8F] mt-0.5">{job.company}</p>

              <div className="flex flex-wrap items-center gap-2 mt-3">
                <span className={`px-2 py-0.5 rounded-md text-[10px] font-medium ${typeColors[job.type] || 'bg-white/5 text-[#8F8F8F]'}`}>
                  {job.type.replace('-', ' ')}
                </span>
                <span className="px-2 py-0.5 rounded-md text-[10px] font-medium bg-white/5 text-[#8F8F8F]">
                  {job.location}
                </span>
                {(job.salary_min || job.salary_max) && (
                  <span className="px-2 py-0.5 rounded-md text-[10px] font-medium bg-white/5 text-[#EAEAEA] font-mono">
                    {job.salary_min ? `$${job.salary_min.toLocaleString()}` : ''}
                    {job.salary_min && job.salary_max ? ' — ' : ''}
                    {job.salary_max ? `$${job.salary_max.toLocaleString()}` : ''}
                  </span>
                )}
              </div>

              {job.skills.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mt-3">
                  {job.skills.slice(0, 4).map((skill) => (
                    <span key={skill} className="px-2 py-0.5 rounded text-[10px] bg-white/[0.04] text-[#8F8F8F]">
                      {skill}
                    </span>
                  ))}
                  {job.skills.length > 4 && (
                    <span className="px-2 py-0.5 rounded text-[10px] bg-white/[0.04] text-[#8F8F8F]">
                      +{job.skills.length - 4}
                    </span>
                  )}
                </div>
              )}
            </div>

            <div className="text-right shrink-0">
              <p className="text-xs text-[#8F8F8F]">{job.application_count} applications</p>
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  )
}
