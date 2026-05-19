# Product Roadmap — 7963

## 18-Month Roadmap

### Q1 2027 — MVP Launch

**Theme:** Core Platform Go-Live

| Feature | Description | Priority |
|---------|-------------|----------|
| Rider profiles with portfolio upload | Photo, bio, stats, video uploads | P0 |
| Basic content feed (video + text) | Scrollable feed with likes, comments, shares | P0 |
| User auth system (Rider/Fan/Company) | 3-tier registration, JWT auth | P0 |
| Basic AI performance scoring | v1 scoring based on telemetry + video analysis | P0 |
| Video upload + transcoding | S3 upload, FFmpeg transcoding pipeline | P0 |
| Company profile pages | Team pages with talent search | P1 |
| Search (riders, content, companies) | Elasticsearch-based global search | P1 |
| Admin dashboard | User management, content moderation | P1 |
| Notification system | Email + in-app notifications | P1 |

**Milestone:** 500 riders, 10K MAU, NPS > 30

### Q2 2027 — Growth Features

**Theme:** Engagement & AI

| Feature | Description | Priority |
|---------|-------------|----------|
| Advanced telemetry AI | Real-time telemetry ingestion + analysis | P0 |
| Multi-language support | i18n framework, top 5 languages | P0 |
| Mobile responsive web | Full mobile optimization (PWA) | P0 |
| Livestreaming (v1) | Basic live streaming via WebRTC | P1 |
| Company scouting tools | Saved searches, candidate scoring | P1 |
| Video CV builder | Template-based CV creation from profile | P1 |
| Rider challenges | Weekly contests with leaderboards | P1 |
| AI content moderation | Auto-flag inappropriate content | P1 |
| Follow system | Follow riders, companies, topics | P1 |

**Milestone:** Enhanced AI pipeline, mobile-ready, 25K MAU

### Q3 2027 — Monetization

**Theme:** Revenue Launch

| Feature | Description | Priority |
|---------|-------------|----------|
| Subscription system (Stripe) | Tier management, billing, invoices | P0 |
| Payment processing | Stripe Connect for marketplace | P0 |
| Fan Premium tier launch | Ad-free experience, exclusive content | P0 |
| Rider Pro tier launch | AI analytics, sponsorship matching | P0 |
| Company Basic tier launch | Talent search, job postings | P0 |
| Ad platform (CPM/CPC) | In-feed video ads, display ads | P1 |
| Content boost system | Promoted content in discovery feed | P1 |
| Affiliate/referral tracking | Referral links + rewards | P1 |
| Ad server integration | GAM / custom ad server | P1 |

**Milestone:** First paid users, $5K MRR, 50K MAU

### Q4 2027 — Marketplace

**Theme:** Ecosystem Launch

| Feature | Description | Priority |
|----------|-------------|----------|
| Sponsorship marketplace | Rider-sponsor matching platform | P0 |
| Job board | Company job postings + rider applications | P0 |
| Direct messaging | In-app messaging between users | P1 |
| Pay-per-hire system | Commission-based recruitment | P1 |
| Contract management | Digital contract signing for sponsorships | P1 |
| Escrow payment system | Hold payments for marketplace transactions | P1 |
| Reviews + ratings | Rate riders, companies, sponsors | P1 |

**Milestone:** Sponsorship marketplace live, 100K MAU, $200K ARR

### Q1 2028 — Enterprise

**Theme:** B2B & Scale

| Feature | Description | Priority |
|----------|-------------|----------|
| B2B API (v1) | REST API for rider data + scoring | P0 |
| White-label solutions | Custom branding for teams/leagues | P1 |
| Data intelligence products | Aggregate analytics, trend reports | P1 |
| Enterprise SSO | SAML/OIDC for company accounts | P1 |
| Audit logs | Enterprise compliance logging | P1 |
| SLA monitoring | Uptime, latency dashboards | P1 |
| Custom integrations | API webhooks, Zapier, custom pipelines | P1 |

**Milestone:** First enterprise contract, 200K MAU, $500K ARR

### Q2 2028 — Global Expansion

**Theme:** International Scale

| Feature | Description | Priority |
|----------|-------------|----------|
| EU market entry | GDPR compliance, EU hosting | P0 |
| Multi-language expansion | 10+ languages (JP, KR, HI, PT, AR, etc.) | P0 |
| Regional partnerships | EU + Asia partnership onboarding | P1 |
| Localized content | Regional feeds, local events | P1 |
| Currency localization | Multi-currency support | P1 |
| Regional tax compliance | VAT, GST auto-calculation | P1 |

**Milestone:** 3 geographic markets, 500K MAU, $1.5M+ ARR

---

## Technical Roadmap

| Quarter | Infrastructure | AI/ML | Mobile |
|---------|---------------|-------|--------|
| Q1 2027 | AWS EKS, RDS, S3, CloudFront | v1 scoring model | PWA |
| Q2 2027 | ElastiCache, SQS, auto-scaling | Real-time telemetry AI | Mobile web |
| Q3 2027 | Stripe integration, payment infra | Content recommendation v2 | React Native prototype |
| Q4 2027 | WebSocket for live streaming | Marketplace matching AI | iOS beta |
| Q1 2028 | API gateway, rate limiting | Enterprise scoring API | Android beta |
| Q2 2028 | Multi-region deployment | Multi-language NLP | v1.0 iOS + Android |

---

## Key Dependencies

| Dependency | Type | Timeline | Risk Level |
|------------|------|----------|------------|
| Stripe Connect | Third-party | Q3 2027 | Low |
| GDPR compliance | Legal | Q1 2028 | Medium |
| Mobile app developers | Hiring | Q2 2027 | High |
| AI/ML engineers | Hiring | Q1 2027 | High |
| EU hosting (AWS Frankfurt) | Infrastructure | Q1 2028 | Low |

---

## Quarterly Success Gates

| Quarter | Gate Criteria |
|---------|---------------|
| Q1 2027 | 500 riders, 10K MAU, NPS > 30, platform stable (<1% error rate) |
| Q2 2027 | 25K MAU, mobile functional, AI scoring v2 live |
| Q3 2027 | First subscription revenue, $5K MRR, 50K MAU |
| Q4 2027 | Marketplace live, 100K MAU, $200K ARR |
| Q1 2028 | First enterprise customer, 200K MAU, $500K ARR |
| Q2 2028 | EU market live, 500K MAU, $1.5M+ ARR |
