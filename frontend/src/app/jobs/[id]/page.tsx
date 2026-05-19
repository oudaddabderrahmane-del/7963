'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { useJobStore } from '@/stores/jobStore'
import CVUpload from '@/components/recruitment/CVUpload'
import AIMatchCard from '@/components/recruitment/AIMatchCard'
import LoadingShimmer from '@/components/common/LoadingShimmer'

export default function JobDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { currentJob, isLoading, isApplying, apply, fetchJob, fetchAIMatch, aiMatchScore, aiReasoning } = useJobStore()
  const [showApply, setShowApply] = useState(false)
  const [coverLetter, setCoverLetter] = useState('')
  const [cvUrl, setCvUrl] = useState<string | undefined>()
  const [applied, setApplied] = useState(false)

  useEffect(() => {
    fetchJob(id)
    fetchAIMatch(id)
  }, [fetchJob, fetchAIMatch, id])

  const handleApply = async () => {
    const ok = await apply(id, coverLetter || undefined, cvUrl)
    if (ok) setApplied(true)
  }

  if (isLoading && !currentJob) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <LoadingShimmer count={1} />
      </div>
    )
  }

  if (!currentJob) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <p className="text-sm text-[#8F8F8F]">Position not found</p>
      </div>
    )
  }

  const job = currentJob

  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-4xl mx-auto px-4 py-24">
        <Link href="/jobs" className="inline-flex items-center gap-2 text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors mb-6">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          Back to positions
        </Link>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-6 md:p-8">
            <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
              <div className="flex items-start gap-4">
                <div className="w-16 h-16 rounded-xl bg-black border border-white/5 flex items-center justify-center text-2xl text-[#EAEAEA] font-bold shrink-0">
                  {job.company.charAt(0)}
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-[#EAEAEA]">{job.title}</h1>
                  <p className="text-base text-[#8F8F8F] mt-1">{job.company}</p>
                  <div className="flex flex-wrap items-center gap-2 mt-3">
                    <span className="px-3 py-1 rounded-full text-[10px] font-medium bg-white/10 text-[#EAEAEA] uppercase tracking-wider">
                      {job.type.replace('-', ' ')}
                    </span>
                    <span className="px-3 py-1 rounded-full text-[10px] font-medium bg-white/5 text-[#8F8F8F]">
                      {job.location}
                    </span>
                    {(job.salary_min || job.salary_max) && (
                      <span className="px-3 py-1 rounded-full text-[10px] font-medium bg-white/5 text-[#EAEAEA] font-mono">
                        {job.salary_min ? `$${job.salary_min.toLocaleString()}` : ''}
                        {job.salary_min && job.salary_max ? ' — ' : ''}
                        {job.salary_max ? `$${job.salary_max.toLocaleString()}` : ''}
                      </span>
                    )}
                    {job.featured && (
                      <span className="px-3 py-1 rounded-full text-[10px] font-medium bg-white text-black uppercase tracking-wider">
                        Featured
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <div className="flex gap-2">
                {!applied ? (
                  <button
                    onClick={() => setShowApply(!showApply)}
                    className="px-6 py-3 rounded-xl bg-white text-black text-sm font-semibold hover:opacity-90 transition-opacity"
                  >
                    {showApply ? 'Cancel' : 'Apply Now'}
                  </button>
                ) : (
                  <div className="flex items-center gap-2 px-6 py-3 rounded-xl bg-white/5 text-[#EAEAEA] text-sm">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polyline points="20 6 9 17 4 12" />
                    </svg>
                    Applied
                  </div>
                )}
              </div>
            </div>

            <p className="text-xs text-[#8F8F8F] mt-4">{job.application_count} applicants</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="md:col-span-2 space-y-6">
              <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
                <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Description</h2>
                <p className="text-sm text-[#8F8F8F] leading-relaxed whitespace-pre-line">{job.description}</p>
              </div>

              <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
                <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Requirements</h2>
                <ul className="space-y-2">
                  {job.requirements.map((req, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-[#8F8F8F]">
                      <span className="w-1 h-1 rounded-full bg-white/20 mt-2 shrink-0" />
                      {req}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
                <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Responsibilities</h2>
                <ul className="space-y-2">
                  {job.responsibilities.map((resp, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-[#8F8F8F]">
                      <span className="w-1 h-1 rounded-full bg-white/20 mt-2 shrink-0" />
                      {resp}
                    </li>
                  ))}
                </ul>
              </div>

              {job.skills.length > 0 && (
                <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
                  <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">Skills</h2>
                  <div className="flex flex-wrap gap-2">
                    {job.skills.map((skill) => (
                      <span key={skill} className="px-3 py-1.5 rounded-lg bg-black border border-white/5 text-xs text-[#8F8F8F]">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {job.telemetry_required && (
                <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
                  <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-2">Telemetry Score Required</h2>
                  <p className="text-sm text-[#8F8F8F]">
                    This position requires telemetry data evaluation.
                    {job.min_ranking && ` Minimum ranking: #${job.min_ranking}`}
                  </p>
                </div>
              )}
            </div>

            <div className="space-y-4">
              <AIMatchCard
                score={aiMatchScore}
                reasoning={aiReasoning}
              />

              <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                <h3 className="text-sm font-medium text-[#EAEAEA] mb-3">Quick Info</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-[#8F8F8F]">Category</span>
                    <span className="text-[#EAEAEA] capitalize">{job.category}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-[#8F8F8F]">Location</span>
                    <span className="text-[#EAEAEA]">{job.location}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-[#8F8F8F]">Posted</span>
                    <span className="text-[#EAEAEA]">{new Date(job.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {showApply && !applied && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-[#111111] border border-white/10 rounded-2xl p-6 space-y-4"
            >
              <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider">Apply for this position</h2>

              <div>
                <p className="text-xs text-[#8F8F8F] mb-2">Cover Letter (optional)</p>
                <textarea
                  value={coverLetter}
                  onChange={(e) => setCoverLetter(e.target.value)}
                  rows={4}
                  placeholder="Tell them why you're the right fit..."
                  className="w-full px-4 py-3 bg-black border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20 resize-none"
                />
              </div>

              <div>
                <p className="text-xs text-[#8F8F8F] mb-2">CV / Resume (optional)</p>
                <CVUpload onUploaded={(url) => setCvUrl(url)} />
              </div>

              <button
                onClick={handleApply}
                disabled={isApplying}
                className="w-full py-3 rounded-xl bg-white text-black text-sm font-semibold disabled:opacity-40 hover:opacity-90 transition-opacity"
              >
                {isApplying ? 'Submitting...' : 'Submit Application'}
              </button>
            </motion.div>
          )}

          {applied && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="bg-[#111111] border border-white/10 rounded-2xl p-8 text-center"
            >
              <div className="w-14 h-14 rounded-full bg-white/10 flex items-center justify-center mx-auto mb-4">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#EAEAEA" strokeWidth="2">
                  <polyline points="20 6 9 17 4 12" />
                </svg>
              </div>
              <h2 className="text-lg font-semibold text-[#EAEAEA]">Application Submitted</h2>
              <p className="text-sm text-[#8F8F8F] mt-2">The team will review your application and reach out if there's a fit.</p>
            </motion.div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
