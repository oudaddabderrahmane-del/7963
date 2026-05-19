# Data Privacy & Security — 7963

## Data Collection by User Type

### Rider Data

| Category | Data Points | Purpose | Retention |
|----------|-------------|---------|-----------|
| Identity | Name, email, date of birth, phone | Account management, verification | Account lifetime + 90 days |
| Profile | Bio, photo, location, social links | Profile display, discovery | Account lifetime |
| Performance | Telemetry (speed, G-force, lap times, GPS tracks, video), race results | AI scoring, performance analytics, leaderboards | Indefinite (anonymized after account deletion) |
| Content | Uploaded videos, photos, live streams | Content platform, monetization | Until deletion by user |
| Payments | Stripe Connect account, payout history | Monetization, subscription billing | 7 years (tax/legal) |
| Device | IP address, device type, browser, OS | Analytics, security, fraud detection | 12 months |
| Communications | Messages, comments, follows | Platform functionality | Account lifetime |
| Verification | Government ID (if required for sponsorships) | Identity verification | 30 days after verification |

### Fan Data

| Category | Data Points | Purpose | Retention |
|----------|-------------|---------|-----------|
| Identity | Name, email | Account management | Account lifetime + 90 days |
| Profile | Username, avatar, preferences | Profile display, content personalization | Account lifetime |
| Consumption | Content viewed, time spent, likes, shares, follows | AI curation, recommendations | 12 months |
| Payments | Subscription payment info (Stripe) | Subscription billing | 7 years (tax/legal) |
| Device | IP address, device type, browser, OS | Analytics, security | 12 months |

### Company Data

| Category | Data Points | Purpose | Retention |
|----------|-------------|---------|-----------|
| Identity | Company name, email, tax ID | Account management, billing | Account lifetime + 90 days |
| Profile | Company bio, logo, website, location | Company profile, search visibility | Account lifetime |
| Payments | Billing info, invoice history | Subscription billing, API billing | 7 years (tax/legal) |
| Activity | Searches, saved profiles, job postings | Platform functionality, analytics | Account lifetime |
| Communications | Messages to riders, applications | Recruitment functionality | Account lifetime + 12 months |

---

## Data Usage

### Permitted Uses

| Use Case | Legal Basis | User Types Affected |
|----------|-------------|---------------------|
| Platform functionality | Contractual necessity | All |
| AI performance scoring | Legitimate interest + consent | Riders |
| Content recommendation | Legitimate interest | Fans, Riders |
| Personalization | Consent | All |
| Advertising | Consent | Fans, Riders |
| Analytics & product improvement | Legitimate interest | All |
| Fraud prevention | Legal obligation | All |
| Compliance (tax, KYC) | Legal obligation | Riders, Companies |

### Data Sharing

| Recipient | Data Shared | Rider Consent Required | Purpose |
|-----------|-------------|----------------------|---------|
| Companies | Rider profile, performance scores, content | Yes (opt-in per application) | Talent scouting |
| Sponsors | Rider profile, audience metrics, performance data | Yes (opt-in per sponsorship) | Sponsorship matching |
| Advertisers | Anonymized aggregate data only | No | Ad targeting |
| Analytics providers | Anonymized usage data | No | Product improvement |
| Payment processors | Payment info (Stripe) | Implied by use | Payment processing |
| AI model providers | Anonymized telemetry data | Yes (ML training consent) | Model improvement |

**Rider Control:** Riders can opt in/out of data sharing for:
- Public profile visibility (scouting)
- AI training uses
- Sponsor matching
- Aggregate analytics

---

## User Rights

| Right | Implementation | Response Time |
|-------|----------------|---------------|
| **Access** | Download all personal data in machine-readable format | 30 days |
| **Deletion** | Delete account and all associated data | 30 days |
| **Portability** | Export data to competitor/platform of choice | 30 days |
| **Rectification** | Edit profile, performance data, preferences | Immediate |
| **Objection** | Opt out of AI processing, sharing, marketing | Immediate |
| **Restriction** | Restrict data processing for specific purposes | 30 days |
| **Withdrawal** | Withdraw consent at any time | Immediate |

---

## Security Measures

### Technical Security

| Category | Measures |
|----------|----------|
| **Encryption at Rest** | AES-256 for all databases (RDS encrypted), S3 server-side encryption |
| **Encryption in Transit** | TLS 1.3 for all API traffic, HTTPS enforced, HSTS headers |
| **Authentication** | JWT with short expiry (15min access, 7-day refresh), OAuth 2.0, MFA support |
| **Authorization** | RBAC for all user types, API key authentication for B2B |
| **Network Security** | VPC isolation, security groups, WAF, DDoS protection (CloudFront + Shield) |
| **Secrets Management** | AWS Secrets Manager, no secrets in code, rotation policies |
| **Logging & Monitoring** | CloudTrail, CloudWatch, audit logs, alerting on suspicious activity |
| **Backup & Recovery** | Daily automated backups, point-in-time recovery (35-day window), cross-region replica |
| **Vulnerability Management** | Regular dependency scanning (Dependabot), SAST/DAST, penetration testing (annual) |
| **Incident Response** | Documented IR plan, 1-hour SLA for critical incidents, post-mortem process |

### Organizational Security

| Category | Measures |
|----------|----------|
| **Access Control** | Least privilege principle, quarterly access reviews, Just-In-Time access |
| **Employee Training** | Annual security awareness training, phishing simulations |
| **Policies** | Data protection policy, acceptable use, password policy, remote work policy |
| **Vendor Management** | Security review of all sub-processors, DPAs in place |
| **Background Checks** | For all employees with data access |

---

## Compliance Roadmap

| Compliance Framework | Timeline | Requirements | Estimated Cost |
|---------------------|----------|--------------|----------------|
| **GDPR** | Q1 2028 (pre-EU launch) | Data mapping, consent management, DPO appointment, DPIA, Breach notification, Data processing register, EU representative | $50K–$75K |
| **CCPA** | Q1 2028 (if California users) | Privacy policy updates, opt-out mechanism, data inventory | $20K–$30K |
| **SOC 2 Type I** | Q2 2028 (pre-enterprise) | Controls implementation, audit preparation, auditor engagement | $50K–$100K |
| **SOC 2 Type II** | Q4 2028 | 6-month monitoring period, Type II audit | $75K–$150K |
| **ISO 27001** | 2029 | Full ISMS implementation, certification audit | $100K–$200K |

### GDPR Implementation Plan

| Step | Timeline | Owner |
|------|----------|-------|
| Data mapping & ROPA | Month 12 | Legal counsel |
| Privacy policy updates | Month 13 | Legal + Product |
| Consent management platform | Month 14 | Engineering |
| DPO appointment | Month 15 | Operations |
| Data processing agreements | Month 15 | Legal |
| EU representative | Month 16 | Operations |
| DPIA for AI scoring | Month 16 | AI/ML + Legal |
| Pre-launch audit | Month 17 | External auditor |
| EU market launch | Month 18 | GTM team |

---

## Data Breach Response Plan

### Severity Levels

| Level | Definition | Response Time | Notification |
|-------|------------|---------------|--------------|
| **L1 - Critical** | User data exposed (PII, payment, credentials) | Immediate (15 min) | All affected users + regulators within 72 hours (GDPR) |
| **L2 - High** | Limited data exposure (non-sensitive profiles) | 1 hour | Affected users within 7 days |
| **L3 - Medium** | Suspicious activity, attempted breach | 4 hours | Internal investigation |
| **L4 - Low** | Automated attack detected and blocked | 24 hours | Logged, monitored |

### Response Team

| Role | Responsibility |
|------|----------------|
| Incident Commander | CTO — coordinates response |
| Security Lead | Lead engineer — technical investigation |
| Legal Counsel | Regulatory notification, liability assessment |
| Communications Lead | COO — external communication, PR |
| Product Lead | CEO — user communication, feature remediation |

---

## Privacy by Design Principles

1. **Data minimization:** Collect only data necessary for platform functionality
2. **Purpose limitation:** Data used only for specified, explicit purposes
3. **User consent:** Granular opt-in/opt-out for all data sharing
4. **Transparency:** Clear, plain-language privacy notices
5. **Security:** State-of-the-art security controls by default
6. **User control:** Self-service tools for data access, deletion, portability
7. **AI ethics:** Regular bias audits for scoring models, human review of decisions
