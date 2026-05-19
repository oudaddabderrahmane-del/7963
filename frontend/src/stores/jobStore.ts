import { create } from 'zustand'
import {
  Job,
  JobApplication,
  JobSearchParams,
  getJobs,
  getJob,
  applyToJob,
  getApplications,
  uploadCV,
  getAIMatchScore,
  scheduleInterview,
} from '@/lib/api/jobs'

interface JobState {
  jobs: Job[]
  totalJobs: number
  currentJob: Job | null
  applications: JobApplication[]
  aiMatchScore: number | null
  aiReasoning: string[]
  isLoading: boolean
  isApplying: boolean

  fetchJobs: (params?: JobSearchParams) => Promise<void>
  fetchJob: (id: string) => Promise<void>
  apply: (jobId: string, cover_letter?: string, cv_url?: string) => Promise<boolean>
  fetchApplications: () => Promise<void>
  uploadCVFile: (file: File) => Promise<string | null>
  fetchAIMatch: (jobId: string) => Promise<void>
  scheduleInterviewDate: (jobId: string, applicationId: string, date: string) => Promise<boolean>
}

export const useJobStore = create<JobState>((set) => ({
  jobs: [],
  totalJobs: 0,
  currentJob: null,
  applications: [],
  aiMatchScore: null,
  aiReasoning: [],
  isLoading: false,
  isApplying: false,

  fetchJobs: async (params) => {
    set({ isLoading: true })
    try {
      const res = await getJobs(params)
      set({ jobs: res.data, totalJobs: res.total, isLoading: false })
    } catch { set({ isLoading: false }) }
  },

  fetchJob: async (id) => {
    set({ isLoading: true })
    try {
      const job = await getJob(id)
      set({ currentJob: job, isLoading: false })
    } catch { set({ isLoading: false }) }
  },

  apply: async (jobId, cover_letter, cv_url) => {
    set({ isApplying: true })
    try {
      await applyToJob(jobId, { cover_letter, cv_url })
      set({ isApplying: false })
      return true
    } catch {
      set({ isApplying: false })
      return false
    }
  },

  fetchApplications: async () => {
    try {
      const res = await getApplications()
      set({ applications: res.data })
    } catch { /* silent */ }
  },

  uploadCVFile: async (file) => {
    try {
      const res = await uploadCV(file)
      return res.url
    } catch { return null }
  },

  fetchAIMatch: async (jobId) => {
    try {
      const res = await getAIMatchScore(jobId)
      set({ aiMatchScore: res.score, aiReasoning: res.reasoning })
    } catch { /* silent */ }
  },

  scheduleInterviewDate: async (jobId, applicationId, date) => {
    try {
      await scheduleInterview(jobId, applicationId, date)
      return true
    } catch { return false }
  },
}))
