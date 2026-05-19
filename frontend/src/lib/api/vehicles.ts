import apiClient from './client'

export interface Company {
  id: string
  name: string
  slug: string
  legal_name?: string
  logo_url?: string
  cover_image?: string
  description?: string
  country?: string
  founded_year?: number
  website?: string
  category?: string
  subcategory?: string
  verified: boolean
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface VehicleModel {
  id: string
  company_id: string
  model_name: string
  generation?: string
  year_start?: number
  year_end?: number
  category?: string
  subcategory?: string
  trim?: string
  body_type?: string
  engine_type?: string
  engine_cc?: number
  cylinders?: number
  horsepower?: number
  torque_nm?: number
  transmission?: string
  drive_type?: string
  weight_kg?: number
  top_speed_kmh?: number
  zero_to_hundred?: number
  fuel_type?: string
  battery_capacity?: number
  drivetrain?: string
  aero_score?: number
  track_score?: number
  reliability_score?: number
  safety_score?: number
  image_url?: string
  gallery_json?: any
  specs_json?: any
  is_active: boolean
  created_at: string
  updated_at: string
  company?: Company
}

export interface TrackData {
  id: string
  name: string
  slug: string
  country?: string
  city?: string
  length_km?: number
  turns?: number
  elevation_change?: number
  lap_record?: string
  record_holder?: string
  track_type?: string
  difficulty_score?: number
  image_url?: string
  map_3d_url?: string
}

export interface SearchResult {
  companies?: { items: Company[]; total: number }
  models?: { items: VehicleModel[]; total: number }
  tracks?: { items: TrackData[]; total: number }
}

export interface AutocompleteResult {
  models: string[]
  companies: string[]
}

export interface DatabaseStats {
  companies: number
  models: number
  tracks: number
  top_categories: { category: string; count: number }[]
  top_hp_models: { name: string; hp: number }[]
}

// Companies
export async function listCompanies(params?: {
  page?: number
  page_size?: number
  search?: string
  country?: string
  category?: string
  verified?: boolean
  sort_by?: string
}): Promise<{ data: Company[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/database/companies', { params })
  return data
}

export async function getCompany(companyId: string): Promise<{ data: Company & { models: VehicleModel[] } }> {
  const { data } = await apiClient.get(`/api/v1/database/companies/${companyId}`)
  return data
}

// Models
export async function listModels(params?: {
  page?: number
  page_size?: number
  search?: string
  company_id?: string
  category?: string
  year_start?: number
  year_end?: number
  hp_min?: number
  hp_max?: number
  body_type?: string
  engine_type?: string
  fuel_type?: string
  transmission?: string
  drive_type?: string
  sort_by?: string
}): Promise<{ data: VehicleModel[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/database/models', { params })
  return data
}

export async function getModel(modelId: string): Promise<{ data: VehicleModel & { company: Company } }> {
  const { data } = await apiClient.get(`/api/v1/database/models/${modelId}`)
  return data
}

// Tracks
export async function listTracks(params?: {
  page?: number
  page_size?: number
  search?: string
  country?: string
  track_type?: string
}): Promise<{ data: TrackData[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/database/tracks', { params })
  return data
}

export async function getTrack(trackId: string): Promise<{ data: TrackData }> {
  const { data } = await apiClient.get(`/api/v1/database/tracks/${trackId}`)
  return data
}

// Search
export async function searchVehicles(q: string, page?: number, page_size?: number): Promise<{ data: SearchResult }> {
  const { data } = await apiClient.get('/api/v1/database/search', { params: { q, page, page_size } })
  return data
}

export async function autocompleteVehicles(q: string): Promise<{ data: AutocompleteResult }> {
  const { data } = await apiClient.get('/api/v1/database/search/autocomplete', { params: { q } })
  return data
}

// Stats
export async function getDatabaseStats(): Promise<{ data: DatabaseStats }> {
  const { data } = await apiClient.get('/api/v1/database/database/stats')
  return data
}
