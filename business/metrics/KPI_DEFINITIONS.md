# KPI Definitions — 7963

## User KPIs

| KPI | Definition | Formula | Target (Seed) | Target (Series A) |
|-----|-----------|---------|---------------|-------------------|
| **MAU** | Monthly Active Users — unique users who engage with platform in last 30 days | Count distinct users with ≥1 session in 30 days | 50K | 200K |
| **DAU** | Daily Active Users — unique users who engage with platform in last 24 hours | Count distinct users with ≥1 session in 24 hours | 10K | 50K |
| **DAU/MAU** | Stickiness ratio — measures daily engagement depth | DAU ÷ MAU | 20% | 25% |
| **New Signups** | Total new user registrations (monthly) | Count of new registrations | 10K/mo | 50K/mo |
| **Activation Rate** | % of signups who complete key activation action (upload content, create profile) | Activated users ÷ Total signups | 60% | 70% |
| **Time to Value (TTV)** | Time from signup to first key action (first upload, first AI score) | Median time in minutes | <10 min | <5 min |
| **Net Promoter Score (NPS)** | Customer loyalty metric | % Promoters - % Detractors | >30 | >50 |
| **Rider-to-Fan Ratio** | Balance of content creators to consumers | Rider MAU ÷ Fan MAU | 1:20 | 1:15 |

## Engagement KPIs

| KPI | Definition | Formula | Target (Seed) | Target (Series A) |
|-----|-----------|---------|---------------|-------------------|
| **Sessions per User** | Average sessions per user per day | Total sessions ÷ MAU ÷ 30 | 2.5 | 3.5 |
| **Session Duration** | Average time spent per session | Total session time ÷ Total sessions | 8 min | 12 min |
| **Content Views** | Total video/content views (monthly) | Count of content views | 500K | 10M |
| **Videos Uploaded** | Total videos uploaded (monthly) | Count of uploads | 2,000 | 50,000 |
| **Live Streams** | Total live streams initiated (monthly) | Count of live streams | 100 | 2,000 |
| **Engagement Rate** | % of content views with like, comment, or share | (Likes + Comments + Shares) ÷ Views | 5% | 8% |
| **Shares per User** | Average shares per user (monthly) | Total shares ÷ MAU | 1.2 | 2.5 |
| **Comments per Post** | Average comments per content item | Total comments ÷ Total posts | 3 | 8 |

## Monetization KPIs

| KPI | Definition | Formula | Target (Seed) | Target (Series A) |
|-----|-----------|---------|---------------|-------------------|
| **MRR** | Monthly Recurring Revenue | Sum of all monthly subscription revenue | $40K | $364K |
| **ARR** | Annual Recurring Revenue | MRR × 12 | $480K | $4.4M |
| **ARPU** | Average Revenue Per User (blended) | Total monthly revenue ÷ MAU | $0.80 | $1.33 |
| **ARPPU** | Average Revenue Per Paying User | Total monthly subscription revenue ÷ Paying users | $8.92 | $11.99 |
| **Conversion Rate** | % of free users who convert to paid | Paying users ÷ Total users | 9% | 14% |
| **Monthly Churn** | % of paying users who cancel in a month | Cancellations ÷ Paying users at start of month | <5% (Pro) | <3% (Pro) |
| **Gross MRR Churn** | Revenue lost to churn (monthly) | Churned MRR ÷ Starting MRR | <8% | <5% |
| **Net MRR Churn** | Gross churn minus expansion revenue | (Churned MRR - Expansion MRR) ÷ Starting MRR | <5% | <2% |
| **LTV** | Lifetime Value — total revenue from a customer | ARPU × Gross Margin × Avg Lifetime (months) | $12 | $85 |
| **CAC** | Customer Acquisition Cost | Total marketing spend ÷ New users acquired | $8.50 | $12 |
| **LTV/CAC** | Return on acquisition investment | LTV ÷ CAC | >3x | >5x |
| **CAC Payback Period** | Months to recover CAC | CAC ÷ (ARPU × Gross Margin) | <6 mo | <3 mo |
| **Gross Margin** | Revenue minus direct costs | (Revenue - COGS) ÷ Revenue | 65% | 78% |
| **Monthly Burn** | Total monthly operating expenses | Sum of all operating expenses | $160K | $550K |
| **Runway** | Months until cash reaches zero | Cash balance ÷ Monthly Burn | 18 mo | 12 mo+ |

## Marketplace KPIs

| KPI | Definition | Formula | Target (Seed) | Target (Series A) |
|-----|-----------|---------|---------------|-------------------|
| **GMV** | Gross Merchandise Value — total value of marketplace transactions | Sum of all transaction values | $50K/mo | $500K/mo |
| **Active Listings** | Active sponsorship/job listings | Count of open listings | 100 | 2,000 |
| **Fill Rate** | % of listings that receive applications/matches | Filled listings ÷ Total listings | 60% | 75% |
| **Take Rate** | Platform commission on marketplace | Commission revenue ÷ GMV | 20% | 20% |
| **Time to Hire** | Days from job post to accepted offer | Median days | 30 days | 14 days |
| **Applications per Job** | Average applications per job listing | Total applications ÷ Total jobs | 15 | 30 |

## Technical KPIs

| KPI | Definition | Target |
|-----|-----------|--------|
| **Uptime** | Platform availability (excl. planned maintenance) | 99.9% (monthly) |
| **p50 Latency (API)** | Median API response time | <200ms |
| **p95 Latency (API)** | 95th percentile API response time | <500ms |
| **p99 Latency (API)** | 99th percentile API response time | <1s |
| **Error Rate** | % of API requests returning 5xx errors | <0.1% |
| **AI Inference Time** | Time to generate performance score from telemetry | <5s |
| **Feed Ranking Time** | Time to generate personalized feed | <500ms |
| **Content Moderation Accuracy** | % of flagged content correctly identified | >99% |
| **Video Transcoding Time** | Time to process and transcode uploaded video | <5min for 1080p |
| **P95 Video Start Time** | Time for video playback to start | <3s |
| **Search Latency** | Time to return search results | <300ms |

## Growth KPIs

| KPI | Definition | Formula | Target (Seed) | Target (Series A) |
|-----|-----------|---------|---------------|-------------------|
| **User Growth Rate (MoM)** | Month-over-month user growth | (New MAU - Previous MAU) ÷ Previous MAU | 40% | 25% |
| **User Growth Rate (YoY)** | Year-over-year user growth | (MAU YoY - Previous YoY) ÷ Previous YoY | — | 300% |
| **Viral Coefficient (K)** | Avg number of new users each existing user brings | Invites × Conversion Rate per invite | 0.8 | 1.2 |
| **Organic vs Paid Ratio** | Ratio of organic signups to paid acquisition | Organic signups ÷ Paid signups | 60:40 | 70:30 |
| **Referral Rate** | % of new signups from referrals | Referral signups ÷ Total signups | 15% | 25% |
| **CAC by Channel** | Cost to acquire a user per marketing channel | Channel spend ÷ Users acquired from channel | See Growth Strategy | See Growth Strategy |

---

## Reporting Cadence

| Frequency | KPIs Reported | Audience |
|-----------|---------------|----------|
| **Daily** | DAU, new signups, revenue (MRR), content views, error rate | Engineering, Product |
| **Weekly** | DAU/MAU, moderation accuracy, new signups by channel, activation rate | Product, Growth |
| **Monthly** | All KPIs, cohort retention, P&L, cash flow, OKR progress | Full team, Board |
| **Quarterly** | Full KPI review, LTV/CAC update, projection vs actual, strategic review | Board, Investors |

---

## KPI Accountability

| Department | Primary KPIs |
|------------|-------------|
| **Product** | Activation rate, DAU/MAU, session duration, NPS, features adoption |
| **Engineering** | Uptime, latency, error rate, AI inference time, video processing time |
| **Growth** | CAC, conversion rate, viral coefficient, organic vs paid ratio, referral rate |
| **Sales** | Company signups, enterprise deals, time to close, ACV (Annual Contract Value) |
| **Community** | Rider onboarding, engagement rate, content uploads, D30 retention |
| **Finance** | MRR, ARR, churn, burn, runway, gross margin, LTV/CAC |
