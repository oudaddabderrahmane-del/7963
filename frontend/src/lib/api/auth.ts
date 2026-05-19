import apiClient from './client'

export interface UserResponse {
  id: string
  username: string
  email: string
  display_name?: string
  avatar_url?: string
  role: string
  is_verified: boolean
  follower_count: number
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: UserResponse
}

export async function firebaseAuth(firebaseToken: string): Promise<AuthResponse> {
  const { data } = await apiClient.post<AuthResponse>('/api/v1/auth/firebase', {
    token: firebaseToken,
  })
  return data
}

export async function getMe(): Promise<UserResponse> {
  const { data } = await apiClient.get<UserResponse>('/api/v1/auth/me')
  return data
}

export async function updateRole(role: 'fan' | 'rider' | 'company'): Promise<UserResponse> {
  const { data } = await apiClient.put<UserResponse>('/api/v1/auth/role', { role })
  return data
}
