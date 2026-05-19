'use client'

import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { useJobStore } from '@/stores/jobStore'
import JobCard from '@/components/recruitment/JobCard'
import LoadingShimmer from '@/components/common/LoadingShimmer'

const CATEGORIES = [
  { value: '', label: 'All Roles' },
  { value: 'rider', label: 'Rider' },
  { value: 'engineer', label: 'Engineer' },
  { value: 'mechanic', label: 'Mechanic' },
  { value: 'designer', label: 'Designer' },
  { value: 'marketing', label: 'Marketing' },
  { value: 'management', label: 'Management' },
]

const TYPES = [
  { value: '', label: 'All Types' },
  { value: 'full-time', label: 'Full-Time' },
  { value: 'part-time', label: 'Part-Time' },
  { value: 'contract', label: 'Contract' },
  { value: 'seasonal', label: 'Seasonal' },
]

export default function JobsPage() {
  const { jobs, totalJobs, isLoading, fetchJobs } = useJobStore()
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('')
  const [type, setType] = useState('')

  useEffect(() => {
    fetchJobs({ query: query || undefined, category: category || undefined, type: type || undefined })
  }, [fetchJobs, query, category, type])

  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-5xl mx-auto px-4 py-24">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-4xl font-bold text-[#EAEAEA]">Recruitment</h1>
          <p className="text-[#8F8F8F] mt-2 max-w-2xl">
            Find your next ride. Teams are hiring riders, engineers, mechanics, and more.
          </p>
        </motion.div>

        <div className="flex flex-col sm:flex-row gap-3 mt-8">
          <div className="relative flex-1">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5" className="absolute left-4 top-1/2 -translate-y-1/2">
              <circle cx="11" cy="11" r="8" />
              <line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search roles, companies, skills..."
              className="w-full pl-11 pr-4 py-3 bg-[#111111] border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20"
            />
          </div>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="px-4 py-3 bg-[#111111] border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20"
          >
            {CATEGORIES.map((c) => (
              <option key={c.value} value={c.value}>{c.label}</option>
            ))}
          </select>
          <select
            value={type}
            onChange={(e) => setType(e.target.value)}
            className="px-4 py-3 bg-[#111111] border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20"
          >
            {TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </div>

        <p className="text-xs text-[#8F8F8F] mt-4">{totalJobs} positions available</p>

        <div className="mt-6 space-y-3">
          {isLoading ? (
            <LoadingShimmer count={6} />
          ) : jobs.length === 0 ? (
            <div className="py-20 text-center">
              <p className="text-sm text-[#8F8F8F]">No positions match your search</p>
              <p className="text-xs text-[#8F8F8F]/60 mt-1">Try adjusting filters or check back later</p>
            </div>
          ) : (
            jobs.map((job, i) => <JobCard key={job.id} job={job} index={i} />)
          )}
        </div>
      </div>
    </div>
  )
}
