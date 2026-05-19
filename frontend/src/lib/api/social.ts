import apiClient from './client'

export interface UserProfile {
  id: string
  user_id: string
  name: string
  username: string
  profile_image?: string
  cover_image?: string
  bio?: string
  role: string
  country?: string
  is_verified: boolean
  followers_count: number
  following_count: number
  created_at: string
}

export interface VideoPost {
  id: string
  user_id: string
  title: string
  description?: string
  video_url: string
  thumbnail_url?: string
  duration?: string
  video_type: string
  views: number
  likes: number
  comments_count: number
  created_at: string
}

export interface VideoComment {
  id: string
  video_id: string
  user_id: string
  text: string
  likes: number
  created_at: string
}

export interface Conversation {
  id: string
  type: 'direct' | 'group'
  name?: string
  participants: string[]
  last_message?: {
    content?: string
    sender_id?: string
    created_at?: string
  }
  created_at: string
}

export interface Message {
  id: string
  sender_id: string
  content: string
  message_type: string
  media_url?: string
  is_read: boolean
  created_at: string
}

export interface LiveStream {
  id: string
  user_id: string
  title: string
  description?: string
  stream_key: string
  status: string
  viewer_count: number
  peak_viewers: number
  start_time?: string
  end_time?: string
  created_at: string
}

// Profile API
export async function getMyProfile(): Promise<UserProfile> {
  const { data } = await apiClient.get('/api/v1/profile/me')
  return data.data
}

export async function getProfile(userId: string): Promise<UserProfile> {
  const { data } = await apiClient.get(`/api/v1/profile/${userId}`)
  return data.data
}

export async function updateProfile(updates: Partial<UserProfile>): Promise<UserProfile> {
  const { data } = await apiClient.put('/api/v1/profile/update', updates)
  return data.data
}

export async function uploadProfileImage(file: File): Promise<string> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await apiClient.post('/api/v1/profile/upload-image', form)
  return data.data.url
}

export async function listProfiles(params?: {
  page?: number
  page_size?: number
  role?: string
  country?: string
}): Promise<{ data: UserProfile[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/profile/', { params })
  return data
}

// Video API
export async function uploadVideo(
  title: string,
  description: string,
  videoType: string,
  file: File
): Promise<VideoPost> {
  const form = new FormData()
  form.append('title', title)
  form.append('description', description)
  form.append('video_type', videoType)
  form.append('file', file)
  const { data } = await apiClient.post('/api/v1/videos/upload', form)
  return data.data
}

export async function getVideoFeed(params?: {
  page?: number
  page_size?: number
  video_type?: string
}): Promise<{ data: VideoPost[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/videos/feed', { params })
  return data
}

export async function getTrendingVideos(params?: {
  page?: number
  page_size?: number
}): Promise<{ data: VideoPost[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/videos/trending', { params })
  return data
}

export async function getVideo(videoId: string): Promise<VideoPost> {
  const { data } = await apiClient.get(`/api/v1/videos/${videoId}`)
  return data.data
}

export async function likeVideo(videoId: string): Promise<{ liked: boolean }> {
  const { data } = await apiClient.post(`/api/v1/videos/${videoId}/like`)
  return data.data
}

export async function commentOnVideo(videoId: string, text: string): Promise<VideoComment> {
  const { data } = await apiClient.post(`/api/v1/videos/${videoId}/comment`, { text })
  return data.data
}

export async function getVideoComments(
  videoId: string,
  page?: number
): Promise<{ data: VideoComment[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get(`/api/v1/videos/${videoId}/comments`, { params: { page } })
  return data
}

// Live API
export async function startLiveStream(data: {
  title: string
  description?: string
}): Promise<LiveStream> {
  const { data: res } = await apiClient.post('/api/v1/live/start', data)
  return res.data
}

export async function endLiveStream(streamId: string): Promise<LiveStream> {
  const { data } = await apiClient.post('/api/v1/live/end', { stream_id: streamId })
  return data.data
}

export async function getActiveStreams(params?: {
  page?: number
  page_size?: number
}): Promise<{ data: LiveStream[]; total: number; page: number; pages: number }> {
  const { data } = await apiClient.get('/api/v1/live/active', { params })
  return data
}

export async function getStream(streamId: string): Promise<LiveStream> {
  const { data } = await apiClient.get(`/api/v1/live/${streamId}`)
  return data.data
}

// Chat API
export async function createDirectChat(targetUserId: string): Promise<Conversation> {
  const { data } = await apiClient.post('/api/v1/chat/create', { target_user_id: targetUserId })
  return data.data
}

export async function getConversations(): Promise<Conversation[]> {
  const { data } = await apiClient.get('/api/v1/chat/conversations')
  return data.data
}

export async function getMessages(
  conversationId: string,
  page?: number
): Promise<{ data: Message[]; page: number }> {
  const { data } = await apiClient.get(`/api/v1/chat/${conversationId}/messages`, { params: { page } })
  return data
}

export async function sendMessage(
  conversationId: string,
  content: string,
  messageType?: string,
  mediaUrl?: string
): Promise<Message> {
  const { data } = await apiClient.post(`/api/v1/chat/${conversationId}/send`, {
    content,
    message_type: messageType,
    media_url: mediaUrl,
  })
  return data.data
}

export async function createGroupChat(
  name: string,
  memberIds: string[]
): Promise<Conversation> {
  const { data } = await apiClient.post('/api/v1/chat/group/create', {
    name,
    member_ids: memberIds,
  })
  return data.data
}

export async function addGroupMember(
  conversationId: string,
  userId: string
): Promise<{ id: string }> {
  const { data } = await apiClient.post('/api/v1/chat/group/add-member', {
    conversation_id: conversationId,
    user_id: userId,
  })
  return data.data
}

export async function searchUsers(query: string): Promise<any[]> {
  const { data } = await apiClient.get('/api/v1/chat/search-users', { params: { q: query } })
  return data.data || []
}

export async function editMessage(messageId: string, content: string): Promise<Message> {
  const { data } = await apiClient.post(`/api/v1/chat/${messageId}/edit`, { content })
  return data.data
}

export async function deleteMessage(messageId: string): Promise<void> {
  await apiClient.delete(`/api/v1/chat/${messageId}`)
}

export async function markMessagesRead(conversationId: string): Promise<{ count: number }> {
  const { data } = await apiClient.post(`/api/v1/chat/${conversationId}/read`)
  return data.data
}

export async function getUnreadCounts(): Promise<{ conversation_id: string; unread_count: number }[]> {
  const { data } = await apiClient.get('/api/v1/chat/unread')
  return data.data || []
}

export async function getConversationParticipants(conversationId: string): Promise<any[]> {
  const { data } = await apiClient.get(`/api/v1/chat/${conversationId}/participants`)
  return data.data || []
}

export async function getUserStatus(userId: string): Promise<{ is_online: boolean; last_seen: string | null }> {
  const { data } = await apiClient.get(`/api/v1/chat/user-status/${userId}`)
  return data.data
}

export async function aiChatMessage(content: string, conversationId?: string): Promise<Message> {
  const { data } = await apiClient.post('/api/v1/chat/ai-message', {
    content,
    conversation_id: conversationId,
  })
  return data.data
}

// Create Content API
export async function createPost(data: {
  title: string
  description?: string
  image_url?: string
  tags?: string[]
  category?: string
}): Promise<any> {
  const { data: res } = await apiClient.post('/api/v1/posts/create', data)
  return res.data
}

export async function uploadShort(
  title: string,
  file: File,
  tags?: string[]
): Promise<any> {
  const form = new FormData()
  form.append('title', title)
  form.append('file', file)
  if (tags) form.append('tags', JSON.stringify(tags))
  const { data } = await apiClient.post('/api/v1/shorts/upload', form)
  return data.data
}

export async function getMyContent(params?: {
  type?: string
  page?: number
  page_size?: number
}): Promise<{ data: any[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/content/my', { params })
  return data
}

export async function scheduleLiveStream(data: {
  title: string
  description?: string
  scheduled_at: string
  category?: string
}): Promise<any> {
  const { data: res } = await apiClient.post('/api/v1/live/schedule', data)
  return res.data
}

// ─── Homepage API ──────────────────────────────────────────────────────

export async function getHomeFeed(params?: {
  tab?: string
  page?: number
  page_size?: number
}): Promise<{ data: any[]; total: number; page: number }> {
  const { data } = await apiClient.get('/api/v1/feed/home', { params })
  return data
}

export async function getUpcomingEvents(params?: {
  type?: string
  page?: number
  page_size?: number
}): Promise<{ data: any[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/events/upcoming', { params })
  return data
}

export async function getFeaturedCompanies(params?: {
  industry?: string
  page_size?: number
}): Promise<{ data: any[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/companies/featured', { params })
  return data
}

export async function getTopRiders(params?: {
  sort_by?: string
  limit?: number
}): Promise<{ data: any[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/riders/top', { params })
  return data
}

export async function getEngineeringContent(params?: {
  category?: string
  page_size?: number
}): Promise<{ data: any[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/engineering/feed', { params })
  return data
}

export async function getNotifications(params?: {
  page?: number
  page_size?: number
}): Promise<{ data: any[]; unread_count: number; total: number }> {
  const { data } = await apiClient.get('/api/v1/notifications', { params })
  return data
}

export async function markNotificationRead(notificationId: string): Promise<void> {
  await apiClient.post(`/api/v1/notifications/${notificationId}/read`)
}

export async function globalSearch(query: string, type?: string): Promise<{
  riders: any[]
  companies: any[]
  content: any[]
  events: any[]
}> {
  const { data } = await apiClient.get('/api/v1/search/global', { params: { q: query, type } })
  return data.data || { riders: [], companies: [], content: [], events: [] }
}

export async function followCompany(companyId: string): Promise<{ following: boolean }> {
  const { data } = await apiClient.post(`/api/v1/companies/${companyId}/follow`)
  return data.data
}

export async function scoutRider(riderId: string, message?: string): Promise<{ sent: boolean }> {
  const { data } = await apiClient.post('/api/v1/riders/scout', { rider_id: riderId, message })
  return data.data
}

export async function getCreatorAnalytics(): Promise<{
  followers: number
  total_views: number
  engagement_rate: number
  viral_score: number
  best_posting_time: string
  recommended_category: string
  videos_count: number
  shorts_count: number
}> {
  const { data } = await apiClient.get('/api/v1/analytics/creator')
  return data.data
}
