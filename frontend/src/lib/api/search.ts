import apiClient from './client'

export interface SearchResults {
  query: string
  results: {
    riders: { data: any[]; total: number }
    videos: { data: any[]; total: number }
    companies: { data: any[]; total: number }
    vehicles: { data: any[]; total: number }
    posts: { data: any[]; total: number }
    jobs: { data: any[]; total: number }
  }
}

export async function globalSearch(
  q: string,
  page = 1,
  pageSize = 10
): Promise<SearchResults> {
  const { data } = await apiClient.get('/api/v1/search/', {
    params: { q, page, page_size: pageSize },
  })
  return data
}

export async function getSearchSuggestions(
  q: string,
  limit = 5
): Promise<string[]> {
  const { data } = await apiClient.get('/api/v1/search/suggest', {
    params: { q, limit },
  })
  return data.data
}
