import apiClient from './client'

export interface CompanyProfile {
  id: string
  user_id: string
  company_name: string
  industry: string
  description?: string
  website?: string
  logo_url?: string
  size?: string
  headquarters?: string
  is_verified: boolean
  follower_count: number
  open_jobs_count: number
}

export async function createCompanyProfile(data: {
  company_name: string
  industry?: string
  description?: string
  website?: string
  logo_url?: string
}): Promise<CompanyProfile> {
  const { data: res } = await apiClient.post<CompanyProfile>('/api/v1/companies/profile', data)
  return res
}

export async function getMyCompanyProfile(): Promise<CompanyProfile> {
  const { data } = await apiClient.get<CompanyProfile>('/api/v1/companies/profile/me')
  return data
}

export async function searchCompanies(params: {
  industry?: string
  query?: string
  page?: number
}): Promise<{ data: CompanyProfile[] }> {
  const { data } = await apiClient.get('/api/v1/companies/search', { params })
  return data
}
