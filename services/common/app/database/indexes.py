CHAT_INDEXES = [
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_messages_conv_created ON messages (conversation_id, created_at DESC)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_messages_sender ON messages (sender_id, created_at DESC)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_messages_unread ON messages (conversation_id, is_read) WHERE sender_id != $1",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_conversation_participants_user ON conversation_participants (user_id, conversation_id)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_user_status_online ON user_statuses (is_online) WHERE is_online = true",
]

FEED_INDEXES = [
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_videos_user_created ON videos (user_id, created_at DESC)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_videos_type_score ON videos (video_type, engagement_score DESC) WHERE is_active = true",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_videos_trending ON videos (created_at, engagement_score DESC) WHERE is_active = true",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_likes_video ON likes (video_id)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_comments_video ON comments (video_id, created_at)",
]

PROFILE_INDEXES = [
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_profiles_role ON profiles (role) WHERE is_active = true",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_profiles_country ON profiles (country, role) WHERE is_active = true",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_profiles_username ON profiles (username)",
    "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_profiles_engagement ON profiles (engagement_score DESC) WHERE is_active = true",
]


def get_all_indexes():
    return CHAT_INDEXES + FEED_INDEXES + PROFILE_INDEXES
