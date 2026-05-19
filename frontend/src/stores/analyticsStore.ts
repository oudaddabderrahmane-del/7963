import { create } from 'zustand'
import {
  AnalyticsOverview,
  DailyMetric,
  ViewerSegment,
  GeoMetric,
  HeatmapEntry,
  ContentPerformance,
  RevenueBreakdown,
  getAnalyticsSummary,
  getAnalyticsRealtime,
  getHeatmap,
  getDemographics,
} from '@/lib/api/analytics'

interface AnalyticsState {
  overview: AnalyticsOverview | null
  daily: DailyMetric[]
  segments: ViewerSegment[]
  geo: GeoMetric[]
  heatmap: HeatmapEntry[]
  topContent: ContentPerformance[]
  revenue: RevenueBreakdown | null
  realtime: { active_viewers: number; views_today: number; watch_time_today: number; revenue_today: number } | null
  isLoading: boolean
  period: '7d' | '30d' | '90d' | '1y'

  fetchSummary: (period?: '7d' | '30d' | '90d' | '1y') => Promise<void>
  fetchRealtime: () => Promise<void>
  fetchHeatmap: (period?: '7d' | '30d') => Promise<void>
  fetchDemographics: () => Promise<void>
  setPeriod: (period: '7d' | '30d' | '90d' | '1y') => void
}

export const useAnalyticsStore = create<AnalyticsState>((set) => ({
  overview: null,
  daily: [],
  segments: [],
  geo: [],
  heatmap: [],
  topContent: [],
  revenue: null,
  realtime: null,
  isLoading: false,
  period: '30d',

  fetchSummary: async (period) => {
    set({ isLoading: true })
    try {
      const res = await getAnalyticsSummary(period)
      set({
        overview: res.overview,
        daily: res.daily,
        segments: res.segments,
        geo: res.geo,
        heatmap: res.heatmap,
        topContent: res.top_content,
        revenue: res.revenue,
        isLoading: false,
      })
    } catch { set({ isLoading: false }) }
  },

  fetchRealtime: async () => {
    try {
      const realtime = await getAnalyticsRealtime()
      set({ realtime })
    } catch { /* silent */ }
  },

  fetchHeatmap: async (period = '30d') => {
    try {
      const heatmap = await getHeatmap(period)
      set({ heatmap })
    } catch { /* silent */ }
  },

  fetchDemographics: async () => {
    try {
      const data = await getDemographics()
      set({ segments: data.age, geo: data.geo })
    } catch { /* silent */ }
  },

  setPeriod: (period) => set({ period }),
}))
