/**
 * Type definitions for the application
 */

export interface User {
  id: number
  username: string
  email: string
  full_name?: string
  is_active: boolean
  is_verified: boolean
  is_admin: boolean
  bio?: string
  avatar_url?: string
  cover_url?: string
  location?: string
  website?: string
  created_at: string
  updated_at: string
}

export interface Post {
  id: number
  author_id: number
  title: string
  content: string
  image_url?: string
  video_url?: string
  is_published: boolean
  created_at: string
  updated_at: string
}

export interface Comment {
  id: number
  post_id: number
  author_id: number
  content: string
  created_at: string
  updated_at: string
}

export interface Vehicle {
  id: number
  brand_id: number
  name: string
  model: string
  year: number
  type: string
  engine_type?: string
  power?: number
  torque?: number
  weight?: number
  acceleration_0_100?: number
  top_speed?: number
  description?: string
  image_url?: string
  created_at: string
}

export interface Product {
  id: number
  name: string
  description?: string
  category: string
  price: number
  currency: string
  stock: number
  image_url?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Livestream {
  id: number
  author_id: number
  title: string
  description?: string
  category: string
  thumbnail_url?: string
  is_live: boolean
  viewers: number
  created_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}
