'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { useAnalyticsStore } from '@/stores/analyticsStore'
import StatCard from '@/components/analytics/StatCard'
import MetricChart from '@/components/analytics/MetricChart'
import ViewerHeatmap from '@/components/analytics/ViewerHeatmap'
import RealtimeMetrics from '@/components/analytics/RealtimeMetrics'
import LoadingShimmer from '@/components/common/LoadingShimmer'

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'content', label: 'Content' },
  { id: 'audience', label: 'Audience' },
  { id: 'engagement', label: 'Engagement' },
  { id: 'revenue', label: 'Revenue' },
] as const

const PERIODS = ['7d', '30d', '90d', '1y'] as const

type TabId = typeof TABS[number]['id']

export default function AnalyticsCommandCenter() {
  const {
    overview, daily, segments, geo, heatmap, topContent, revenue,
    isLoading, period, fetchSummary, fetchHeatmap, setPeriod,
  } = useAnalyticsStore()

  const [tab, setTab] = useState<TabId>('overview')

  useEffect(() => {
    fetchSummary(period)
    if (period === '7d' || period === '30d') fetchHeatmap(period)
    else fetchHeatmap('30d')
  }, [fetchSummary, fetchHeatmap, period])

  const fmt = (n: number) => n.toLocaleString()
  const fmtUSD = (n: number) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 0 }).format(n)
  const fmtPct = (n: number) => `${n.toFixed(1)}%`

  if (isLoading && !overview) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <LoadingShimmer count={1} />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-[1400px] mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-xl font-bold text-[#EAEAEA]">Analytics Command Center</h1>
            <p className="text-xs mt-1 text-[#8F8F8F]">Real-time performance intelligence</p>
          </div>
          <div className="flex gap-1 bg-[#111111] rounded-lg p-0.5 border border-white/5">
            {PERIODS.map((p) => (
              <button key={p} onClick={() => setPeriod(p)}
                className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${period === p ? 'bg-white/10 text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA]'}`}
              >{p}</button>
            ))}
          </div>
        </div>

        <RealtimeMetrics />

        <div className="flex gap-2 mt-6 mb-6 overflow-x-auto pb-1">
          {TABS.map((t) => (
            <button key={t.id} onClick={() => setTab(t.id)}
              className={`px-4 py-2 rounded-lg text-xs font-medium transition-all whitespace-nowrap ${
                tab === t.id ? 'text-white bg-white/10 border border-white/12' : 'text-white/40 hover:text-white/60'
              }`}
            >{t.label}</button>
          ))}
        </div>

        {!overview ? (
          <div className="text-center py-20">
            <p className="text-sm text-[#8F8F8F]">No analytics data available</p>
          </div>
        ) : (
          <>
            {tab === 'overview' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard label="DAU" value={fmt(overview.dau)} sub="Daily active users" trend={{ value: 12.5, positive: true }} large delay={0} />
                  <StatCard label="MAU" value={fmt(overview.mau)} sub="Monthly active users" trend={{ value: 8.3, positive: true }} large delay={0.05} />
                  <StatCard label="Watch Time" value={`${(overview.watch_time_minutes / 60).toFixed(0)}h`} sub="Total watch time" delay={0.1} />
                  <StatCard label="Total Views" value={fmt(overview.total_views)} sub="All time" large delay={0.15} />
                </div>

                {daily.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <MetricChart data={daily.map(d => ({ date: d.date, value: d.views }))} label="Daily Views" height={160} />
                  </div>
                )}

                <div className="grid sm:grid-cols-2 gap-4">
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Key Metrics</h3>
                    <div className="space-y-3">
                      {[
                        { label: 'Engagement Rate', value: fmtPct(overview.engagement_rate), max: 10 },
                        { label: 'CTR', value: fmtPct(overview.ctr), max: 15 },
                        { label: 'Retention', value: fmtPct(overview.retention_rate), max: 100 },
                        { label: 'Viral Score', value: fmtPct(overview.viral_score), max: 100 },
                      ].map((m) => {
                        const pct = Math.min((parseFloat(m.value) / m.max) * 100, 100)
                        return (
                          <div key={m.label}>
                            <div className="flex justify-between text-xs mb-1">
                              <span className="text-[#8F8F8F]">{m.label}</span>
                              <span className="font-mono font-medium text-[#EAEAEA]">{m.value}</span>
                            </div>
                            <div className="h-1.5 rounded-full bg-black overflow-hidden">
                              <div className="h-full rounded-full bg-white/20 transition-all" style={{ width: `${pct}%` }} />
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>

                  {heatmap.length > 0 && (
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Viewer Activity Heatmap</h3>
                      <ViewerHeatmap data={heatmap} />
                    </div>
                  )}
                </div>
              </motion.div>
            )}

            {tab === 'content' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard label="Videos" value={fmt(overview.videos_count)} delay={0} />
                  <StatCard label="Shorts" value={fmt(overview.shorts_count)} delay={0.05} />
                  <StatCard label="Views per Content" value={overview.videos_count + overview.shorts_count > 0 ? fmt(Math.round(overview.total_views / (overview.videos_count + overview.shorts_count))) : '0'} delay={0.1} />
                  <StatCard label="Watch Time / View" value={overview.total_views > 0 ? `${(overview.watch_time_minutes / overview.total_views).toFixed(1)}m` : '—'} delay={0.15} />
                </div>

                {topContent.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Top Performing Content</h3>
                    <div className="space-y-2">
                      {topContent.slice(0, 5).map((c, i) => (
                        <div key={c.id} className="flex items-center gap-3 py-2 border-b border-white/5 last:border-0">
                          <span className="text-[10px] font-mono text-[#8F8F8F] w-5">#{i + 1}</span>
                          <div className="flex-1 min-w-0">
                            <p className="text-xs text-[#EAEAEA] truncate">{c.title}</p>
                            <div className="flex gap-3 mt-0.5 text-[9px] text-[#8F8F8F]">
                              <span>{fmt(c.views)} views</span>
                              <span>{c.avg_watch_seconds}s avg</span>
                              <span>CTR {c.ctr.toFixed(1)}%</span>
                            </div>
                          </div>
                          <span className={`text-[10px] font-mono font-semibold ${c.virality_score > 70 ? 'text-[#EAEAEA]' : 'text-[#8F8F8F]'}`}>
                            {c.virality_score.toFixed(0)}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {daily.length > 0 && (
                  <div className="grid sm:grid-cols-3 gap-4">
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <MetricChart data={daily.map(d => ({ date: d.date, value: d.likes }))} label="Likes" height={80} />
                    </div>
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <MetricChart data={daily.map(d => ({ date: d.date, value: d.comments }))} label="Comments" height={80} />
                    </div>
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <MetricChart data={daily.map(d => ({ date: d.date, value: d.shares }))} label="Shares" height={80} />
                    </div>
                  </div>
                )}
              </motion.div>
            )}

            {tab === 'audience' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard label="Followers" value={fmt(overview.followers)} large delay={0} />
                  <StatCard label="Views per Follower" value={overview.followers > 0 ? (overview.total_views / overview.followers).toFixed(1) : '0'} delay={0.05} />
                  <StatCard label="Engagement Rate" value={fmtPct(overview.engagement_rate)} delay={0.1} />
                  <StatCard label="Viral Potential" value={overview.viral_score.toFixed(1)} sub="Out of 100" delay={0.15} />
                </div>

                {segments.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Age Demographics</h3>
                    <div className="space-y-2">
                      {segments.map((s) => (
                        <div key={s.age_group} className="space-y-1">
                          <div className="flex justify-between text-xs">
                            <span className="text-[#8F8F8F]">{s.age_group}</span>
                            <span className="text-[#EAEAEA] font-mono">{s.percentage.toFixed(1)}%</span>
                          </div>
                          <div className="h-1.5 rounded-full bg-black overflow-hidden">
                            <div className="h-full rounded-full bg-white/20 transition-all" style={{ width: `${s.percentage}%` }} />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {geo.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Top Countries</h3>
                    <div className="space-y-2">
                      {geo.slice(0, 8).map((g) => (
                        <div key={g.country} className="flex items-center gap-3">
                          <span className="text-xs text-[#EAEAEA] w-6 shrink-0">{g.flag || ''}</span>
                          <span className="text-xs text-[#8F8F8F] flex-1">{g.country}</span>
                          <div className="flex-1 h-1.5 rounded-full bg-black overflow-hidden max-w-[120px]">
                            <div className="h-full rounded-full bg-white/20" style={{ width: `${g.percentage}%` }} />
                          </div>
                          <span className="text-xs font-mono text-[#EAEAEA] w-12 text-right">{g.percentage.toFixed(0)}%</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {heatmap.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">When Viewers Are Active</h3>
                    <ViewerHeatmap data={heatmap} />
                  </div>
                )}
              </motion.div>
            )}

            {tab === 'engagement' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard label="Engagement Rate" value={fmtPct(overview.engagement_rate)} sub="Target: >5%" large delay={0} />
                  <StatCard label="CTR" value={fmtPct(overview.ctr)} sub="Click-through rate" delay={0.05} />
                  <StatCard label="Retention" value={fmtPct(overview.retention_rate)} sub="Audience retention" delay={0.1} />
                  <StatCard label="Viral Score" value={overview.viral_score.toFixed(1)} sub="Out of 100" delay={0.15} />
                </div>

                {daily.length > 0 && (
                  <div className="grid sm:grid-cols-2 gap-4">
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <MetricChart data={daily.map(d => ({ date: d.date, value: d.likes }))} label="Daily Likes" height={120} />
                    </div>
                    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                      <MetricChart data={daily.map(d => ({ date: d.date, value: d.followers_gained }))} label="Followers Gained" height={120} />
                    </div>
                  </div>
                )}

                <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                  <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Engagement Metrics</h3>
                  <div className="space-y-3">
                    {[
                      { label: 'Engagement Rate', value: overview.engagement_rate, max: 10 },
                      { label: 'CTR', value: overview.ctr, max: 15 },
                      { label: 'Retention', value: overview.retention_rate, max: 100 },
                      { label: 'Viral Score', value: overview.viral_score, max: 100 },
                    ].map((m) => {
                      const pct = Math.min((m.value / m.max) * 100, 100)
                      return (
                        <div key={m.label}>
                          <div className="flex justify-between text-xs mb-1">
                            <span className="text-[#8F8F8F]">{m.label}</span>
                            <span className="font-mono font-medium text-[#EAEAEA]">{m.value.toFixed(1)}%</span>
                          </div>
                          <div className="h-2 rounded-full bg-black overflow-hidden">
                            <motion.div
                              initial={{ width: 0 }}
                              animate={{ width: `${pct}%` }}
                              transition={{ duration: 0.6, ease: 'easeOut' }}
                              className="h-full rounded-full bg-white/30"
                            />
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>
              </motion.div>
            )}

            {tab === 'revenue' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard label="Total Revenue" value={fmtUSD(overview.revenue)} large delay={0} />
                  <StatCard label="Tips" value={revenue ? fmtUSD(revenue.tips) : '$0'} delay={0.05} />
                  <StatCard label="Subscriptions" value={revenue ? fmtUSD(revenue.subscriptions) : '$0'} delay={0.1} />
                  <StatCard label="Super Chat" value={revenue ? fmtUSD(revenue.super_chat) : '$0'} delay={0.15} />
                </div>

                {revenue && revenue.daily.length > 0 && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <MetricChart data={revenue.daily.map(d => ({ date: d.date, value: d.amount }))} label="Daily Revenue" height={160} />
                  </div>
                )}

                {revenue && (
                  <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Revenue Breakdown</h3>
                    <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
                      {[
                        { label: 'Tips', value: revenue.tips, icon: '∑' },
                        { label: 'Subscriptions', value: revenue.subscriptions, icon: '⊚' },
                        { label: 'Super Chat', value: revenue.super_chat, icon: '⊡' },
                        { label: 'Gifts', value: revenue.gifts, icon: '⊠' },
                      ].filter(r => r.value > 0).map((r) => {
                        const pct = revenue.total > 0 ? (r.value / revenue.total) * 100 : 0
                        return (
                          <div key={r.label} className="bg-black border border-white/5 rounded-xl p-4">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-lg text-[#EAEAEA]">{r.icon}</span>
                              <p className="text-xs text-[#8F8F8F]">{r.label}</p>
                            </div>
                            <p className="text-lg font-bold font-mono text-[#EAEAEA]">{fmtUSD(r.value)}</p>
                            <p className="text-[10px] text-[#8F8F8F]">{pct.toFixed(0)}% of total</p>
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )}

                {!revenue && (
                  <div className="text-center py-12">
                    <p className="text-sm text-[#8F8F8F]">No revenue data available for this period</p>
                  </div>
                )}
              </motion.div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
