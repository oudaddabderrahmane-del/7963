# Business Model — 7963

## Value Proposition

### For Riders (Athletes)

- **Performance Analytics:** AI-powered telemetry analysis, lap-by-lap breakdown, corner scoring, comparative benchmarking against pros
- **Content Monetization:** Ad revenue share, subscription earnings, content boosts, sponsorship matching
- **Sponsorship Discovery:** AI-matched sponsorship opportunities based on performance, audience, and brand fit
- **Career Growth:** Professional profile, video CV, job board, recruiter discovery, team applications
- **Community:** Followers, engagement metrics, leaderboards, challenges

### For Fans

- **AI-Curated Content:** Personalized feed of the best rider content — race highlights, training, behind-the-scenes
- **Live Telemetry:** Real-time data visualization during streams — speed, G-force, lap times, position
- **Community:** Follow riders, comment, share, vote in polls, participate in challenges
- **Exclusive Access:** Premium subscriptions unlock exclusive content, AMAs, behind-the-scenes
- **Gamification:** Fantasy leagues, predictions, achievement badges

### For Companies (Teams, Sponsors, Automotive Brands)

- **Talent Scouting:** AI-powered search and scoring of riders by performance metrics, video content, and potential
- **Recruitment Marketplace:** Post jobs, search candidates, video CV reviews, direct messaging
- **Brand Exposure:** Targeted advertising to motorsport audience, sponsored content, live event sponsorship
- **Data Analytics:** Aggregate rider performance data, market intelligence, trend analysis
- **Recruitment API:** Programmatic access to rider database and scoring engine

### For Engineers

- **Performance Data Access:** Raw telemetry data for analysis and design
- **Collaboration:** Connect with teams and riders seeking technical expertise
- **Job Opportunities:** Engineering-specific job board, project-based work
- **Portfolio:** Showcase engineering projects, tuning work, technical content

---

## Revenue Streams

### 1. Subscriptions (45% of projected Year 3 revenue)

Three tiers across three user types:

**Fan Tier:**
- Free: Ads-supported, basic content access, limited features
- Premium ($4.99/mo or $49.99/yr): No ads, exclusive content, early access, badges

**Rider Tier:**
- Free: Basic profile, content upload, standard analytics
- Pro ($9.99/mo or $99.99/yr): AI analytics, video CV, sponsorship matching, priority support, boost credits

**Company Tier:**
- Basic ($49.99/mo or $499.99/yr): Team profile, talent search, limited applications
- Enterprise (Custom $5K–$50K/mo): API access, white-label solutions, dedicated account manager, custom integrations

### 2. Advertising (25% of projected Year 3 revenue)

- **In-Feed Video Ads:** CPM-based, skippable, in content feed
- **Display Ads:** Banner ads on profile pages, discovery pages
- **Live Stream Ads:** Pre-roll, mid-roll, overlay ads during live events
- **Sponsored Content:** Brands pay riders for organic-style content (7963 takes 20%)

### 3. Sponsorship Marketplace (15% of projected Year 3 revenue)

- 20% commission on sponsor–rider transactions facilitated through platform
- End-to-end sponsorship management: discovery, negotiation, payment, fulfillment, analytics
- Performance-based sponsorship contracts with verified metrics

### 4. Content Boosts (10% of projected Year 3 revenue)

- Riders and companies pay to boost content in discovery feeds
- Auction-based pricing with minimum bids
- Targeting by geography, user type, interests

### 5. B2B Data API (5% of projected Year 3 revenue)

- Enterprise API access to rider database, performance data, trend analytics
- Tiered pricing based on query volume and data granularity
- Custom data products for automotive manufacturers and teams

---

## Pricing Strategy

### Consumer Pricing

| Tier | Price (Monthly) | Price (Yearly) | Key Features |
|------|-----------------|----------------|--------------|
| Fan Free | $0 | $0 | Content feed, basic profiles, ads |
| Fan Premium | $4.99 | $49.99 | No ads, exclusive content, badges |
| Rider Free | $0 | $0 | Profile, uploads, basic stats |
| Rider Pro | $9.99 | $99.99 | AI analytics, video CV, sponsorship matching |

### Business Pricing

| Tier | Price (Monthly) | Price (Yearly) | Key Features |
|------|-----------------|----------------|--------------|
| Company Basic | $49.99 | $499.99 | Talent search, profile, applications |
| Company Enterprise | Custom ($5K–$50K) | Custom | API access, white-label, account manager |

### Discount Strategy

- Annual plans: ~17% discount (2 months free)
- Referral discounts: 1 month free per successful referral
- Early adopter pricing: Lock-in at 50% discount for first 6 months
- Education/non-profit: 50% discount on Company Basic

---

## Cost Structure

| Category | Monthly (Seed) | Monthly (Series A) | Notes |
|----------|----------------|-------------------|-------|
| **Infrastructure** | | | |
| AWS EKS (compute) | $8,000 | $35,000 | Container orchestration |
| AWS RDS (database) | $3,000 | $12,000 | PostgreSQL, read replicas |
| ElastiCache (Redis) | $1,500 | $6,000 | Caching, sessions, queues |
| S3 + CloudFront | $2,000 | $8,000 | Media storage + CDN |
| **AI Compute** | | | |
| GPU instances | $5,000 | $25,000 | Model inference + training |
| Embedding inference | $2,000 | $8,000 | Content + user embeddings |
| **Team** | | | |
| Engineering (8 people) | $120,000 | $350,000 | Salaries, benefits, payroll tax |
| G&A (2 people) | $25,000 | $60,000 | Operations, finance |
| **Marketing** | | | |
| User acquisition | $30,000 | $100,000 | Paid ads, influencer partnerships |
| Content production | $5,000 | $20,000 | Video, design, copy |
| **Other** | | | |
| Stripe fees (2.9% + $0.30) | % of revenue | % of revenue | Payment processing |
| Legal & compliance | $8,000 | $15,000 | Counsel, GDPR, SOC 2 prep |
| Insurance | $2,000 | $5,000 | Cyber liability, D&O |
| Office/tools | $5,000 | $15,000 | SaaS, co-working, hardware |

---

## Key Metrics

| Metric | Target (Year 1) | Target (Year 3) |
|--------|-----------------|-----------------|
| Gross Margin | 65% | 78% |
| Contribution Margin | 35% | 55% |
| Operating Margin | -85% | 15% |
| Revenue per Employee | $40K | $185K |
