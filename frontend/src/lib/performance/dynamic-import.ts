import dynamic from 'next/dynamic'

export function createLazyComponent<T>(
  importFn: () => Promise<{ default: React.ComponentType<T> }>,
  loading?: React.ComponentType
) {
  return dynamic(importFn, {
    loading: (loading as any) || (() => null),
    ssr: false,
  })
}

export function createSSRLazyComponent<T>(
  importFn: () => Promise<{ default: React.ComponentType<T> }>,
  loading?: React.ComponentType
) {
  return dynamic(importFn, {
    loading: (loading as any) || (() => null),
    ssr: true,
  })
}

export const LazyVideoPlayer = createSSRLazyComponent<any>(
  () => import('@/components/watch/VideoPlayer')
)

export const LazyCommentSection = createLazyComponent<any>(
  () => import('@/components/watch/CommentSection')
)

export const LazyRecommendationRail = createLazyComponent<any>(
  () => import('@/components/watch/RecommendationRail')
)

export const LazyMiniPlayer = createLazyComponent<any>(
  () => import('@/components/mobile/MiniPlayer')
)

export const LazyBottomSheet = createLazyComponent<any>(
  () => import('@/components/mobile/BottomSheet')
)

export const LazyVoiceNoteRecorder = createLazyComponent<any>(
  () => import('@/components/mobile/VoiceNoteRecorder')
)

export const LazyChatBottomSheet = createLazyComponent<any>(
  () => import('@/components/mobile/ChatBottomSheet')
)

export const LazySuperChat = createLazyComponent<any>(
  () => import('@/components/monetization/SuperChat')
)

export const LazyGiftSystem = createLazyComponent<any>(
  () => import('@/components/monetization/GiftSystem')
)

export const LazyPricingPage = createSSRLazyComponent<any>(
  () => import('@/components/monetization/PricingPage')
)

export const LazyShareSheet = createLazyComponent<any>(
  () => import('@/components/app/ShareSheet')
)

export const LazyAIRecommendations = createLazyComponent<any>(
  () => import('@/components/vehicles/AIRecommendation')
)
