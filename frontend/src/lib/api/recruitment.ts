import apiClient from './client'

export interface JobPost {
  id: string
  company_id: string
  title: string
  category: string
  job_type: string
  location?: string
  is_remote: boolean
  salary_min?: number
  salary_max?: number
  application_count: number
  created_at: string
}

export interface Application {
  id: string
  job_id: string
  rider_id: string
  status: string
  stage: number
  created_at: string
}

export async function createJob(data: {
  title: string
  description: string
  category: string
  job_type?: string
  location?: string
  is_remote?: boolean
  salary_min?: number
  salary_max?: number
  skills?: string[]
}): Promise<{ data: { id: string } }> {
  const { data: res } = await apiClient.post('/api/v1/recruitment/jobs', data)
  return res
}

export async function listJobs(params?: {
  category?: string
  job_type?: string
  is_remote?: boolean
  company_id?: string
  page?: number
}): Promise<{ data: JobPost[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/recruitment/jobs', { params })
  return data
}

export async function applyToJob(jobId: string, coverLetter?: string): Promise<any> {
  const { data } = await apiClient.post(`/api/v1/recruitment/jobs/${jobId}/apply`, { cover_letter: coverLetter })
  return data
}

export async function listApplications(status?: string): Promise<{ data: Application[] }> {
  const { data } = await apiClient.get('/api/v1/recruitment/applications', { params: { status_filter: status } })
  return data
}

export async function advanceApplication(applicationId: string, status: string): Promise<any> {
  const { data } = await apiClient.post(`/api/v1/recruitment/applications/${applicationId}/advance`, { status })
  return data
}
