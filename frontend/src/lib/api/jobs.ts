import apiClient from './client'

export interface Job {
  id: string
  title: string
  company: string
  company_logo?: string
  type: 'full-time' | 'part-time' | 'contract' | 'seasonal'
  category: 'rider' | 'engineer' | 'mechanic' | 'designer' | 'marketing' | 'management' | 'other'
  location: string
  salary_min?: number
  salary_max?: number
  currency: string
  description: string
  requirements: string[]
  responsibilities: string[]
  skills: string[]
  telemetry_required: boolean
  min_ranking?: number
  featured: boolean
  status: 'open' | 'closed' | 'draft'
  created_at: string
  application_count: number
}

export interface JobApplication {
  id: string
  job_id: string
  status: 'pending' | 'reviewed' | 'interview' | 'accepted' | 'rejected'
  cover_letter?: string
  cv_url?: string
  telemetry_score?: number
  ai_match_score?: number
  created_at: string
}

export interface JobSearchParams {
  query?: string
  type?: string
  category?: string
  location?: string
  featured?: boolean
  page?: number
}

export async function getJobs(params?: JobSearchParams): Promise<{ data: Job[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/jobs/', { params })
  return data
}

export async function getJob(id: string): Promise<Job> {
  const { data } = await apiClient.get(`/api/v1/jobs/${id}`)
  return data.data
}

export async function applyToJob(jobId: string, application: {
  cover_letter?: string
  cv_url?: string
}): Promise<void> {
  await apiClient.post(`/api/v1/jobs/${jobId}/apply`, application)
}

export async function getApplications(): Promise<{ data: JobApplication[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/jobs/applications')
  return data
}

export async function uploadCV(file: File): Promise<{ url: string; filename: string }> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await apiClient.post('/api/v1/jobs/upload-cv', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data.data
}

export async function getAIMatchScore(jobId: string): Promise<{ score: number; reasoning: string[] }> {
  const { data } = await apiClient.get(`/api/v1/jobs/${jobId}/ai-match`)
  return data.data
}

export async function getTelemetryScore(jobId: string): Promise<{ score: number; metrics: Record<string, number> }> {
  const { data } = await apiClient.get(`/api/v1/jobs/${jobId}/telemetry-score`)
  return data.data
}

export async function scheduleInterview(jobId: string, applicationId: string, date: string): Promise<void> {
  await apiClient.post(`/api/v1/jobs/${jobId}/applications/${applicationId}/schedule`, { date })
}
