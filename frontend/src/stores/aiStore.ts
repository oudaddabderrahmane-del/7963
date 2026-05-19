import { create } from 'zustand'
import {
  ModerationResult,
  CoachingTip,
  ThumbnailScore,
  SponsorshipMatch,
  TalentScore,
  ViralityPrediction,
  moderateContent,
  getCoachingTips,
  scoreThumbnail,
  matchSponsorships,
  scoutTalent,
  predictVirality,
  batchModerate,
} from '@/lib/api/ai'

interface AIState {
  moderationResults: ModerationResult[]
  coachingTips: CoachingTip[]
  thumbnailScore: ThumbnailScore | null
  sponsorshipMatches: SponsorshipMatch[]
  talentScores: TalentScore[]
  viralityPrediction: ViralityPrediction | null
  isModerating: boolean
  isLoadingTips: boolean

  moderate: (contentId: string, contentType: string) => Promise<ModerationResult | null>
  batchModerateContent: (ids: string[], type: string) => Promise<void>
  fetchCoachingTips: () => Promise<void>
  analyzeThumbnail: (url: string) => Promise<void>
  fetchSponsorships: (creatorId: string) => Promise<void>
  fetchTalent: (criteria?: { category?: string }) => Promise<void>
  predictVirality: (contentId: string) => Promise<void>
}

export const useAIStore = create<AIState>((set) => ({
  moderationResults: [],
  coachingTips: [],
  thumbnailScore: null,
  sponsorshipMatches: [],
  talentScores: [],
  viralityPrediction: null,
  isModerating: false,
  isLoadingTips: false,

  moderate: async (contentId, contentType) => {
    set({ isModerating: true })
    try {
      const result = await moderateContent(contentId, contentType)
      set((state) => ({
        moderationResults: [result, ...state.moderationResults],
        isModerating: false,
      }))
      return result
    } catch { set({ isModerating: false }); return null }
  },

  batchModerateContent: async (ids, type) => {
    set({ isModerating: true })
    try {
      const results = await batchModerate({ content_ids: ids, content_type: type })
      set((state) => ({
        moderationResults: [...results, ...state.moderationResults],
        isModerating: false,
      }))
    } catch { set({ isModerating: false }) }
  },

  fetchCoachingTips: async () => {
    set({ isLoadingTips: true })
    try {
      const tips = await getCoachingTips()
      set({ coachingTips: tips, isLoadingTips: false })
    } catch { set({ isLoadingTips: false }) }
  },

  analyzeThumbnail: async (url) => {
    try {
      const score = await scoreThumbnail(url)
      set({ thumbnailScore: score })
    } catch { /* silent */ }
  },

  fetchSponsorships: async (creatorId) => {
    try {
      const matches = await matchSponsorships(creatorId)
      set({ sponsorshipMatches: matches })
    } catch { /* silent */ }
  },

  fetchTalent: async (criteria) => {
    try {
      const scores = await scoutTalent(criteria)
      set({ talentScores: scores })
    } catch { /* silent */ }
  },

  predictVirality: async (contentId) => {
    try {
      const prediction = await predictVirality(contentId)
      set({ viralityPrediction: prediction })
    } catch { /* silent */ }
  },
}))
