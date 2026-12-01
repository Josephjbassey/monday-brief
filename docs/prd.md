# PRD — CrunchCo Holiday Rush Supply Chain (InterSystems Programming Contest)
**Title:** Holiday Rush Supply Chain — Sam's Monday Morning Warehouse Dashboard  
**Status:** Draft — review-ready  
**Author:** Joseph (jabs) + Hermes Agent  
**Date:** 1 December 2026 (WAT, UTC+01:00)  
**Hackathon:** InterSystems Programming Contest — Holiday Rush Supply Chain  
**Registration opens:** Mon 7 Dec 2026, 06:00 WAT  
**Code deadline:** 21 Dec 2026, 05:59 WAT (20 Dec 23:59 ET) — NO code changes after  
**Folder:** /mnt/Development/Linux/hackathon/intersystems-holiday-rush-2026/  
**Source PRD inputs:** guidelines-summary.md (official InterSystems sources: community post, sc-developer-contest-setup repo, CONTEST_DESCRIPTION.md, OpenExchange contest page)

---

## 1. Problem Statement (one paragraph)

Sam is the warehouse manager at CrunchCo Distribution. On a Monday morning in December she faces three recurring pains: late suppliers delaying POs, expiring stock that could become waste, and warehouse humidity that can damage inventory. She needs a single screen that tells her, at a glance, which suppliers are underperforming, which lot expires next, and whether warehouse humidity is critical — built on InterSystems IRIS + Supply Chain Orchestrator using the official CrunchCo dataset and the intersystems/supplychainorchestrator-community:2026.1-1.7.3 image. Judges will ask: would Sam use this on a Monday morning in December? Data snapshot date is Friday 11 Dec 2026 — treat that as "today" for expiration and lateness unless InterSystems says otherwise.

---

## 2. Goals & Success Metrics

| # | Goal | Metric |
|---|------|--------|
| 1 | Deploy a fully functional IRIS + Supply Chain Orchestrator app on the mandated image | App builds and runs via `setup.sh` + CrunchCo dataset on a fresh Daytona sandbox; judges can reproduce from clean clone |
| 2 | Implement all 4 official tasks with Working code | Supplier Performance KPI cube + KPI, Next-Expiring Lot REST API, Humidity Alerts ingestion + issue creation, Warehouse Dashboard — all deployed and functional |
| 3 | Deliver a Monday-morning demo Sam would actually use | Dashboard shows % expiring inventory, # late sales orders, total revenue by product + the three features; demo video ≤5 min narrated by Joseph showing Sam's Monday morning (not a code walkthrough) |
| 4 | Publish Open Exchange FIRST, then contest submission, before deadline | Repo public on GitHub/GitLab; Open Exchange listing live; contest application submitted before 21 Dec 2026, 05:59 WAT |

---

## 3. Non-Goals (Explicitly Out of Scope)

- Auto-reorder or purchase-order generation (cut to keep scope small; the contest does not forbid it)
- Gift basket builder / custom SKU combinations
- SMS/email notifications (mock humidity feed only; optional live source noted)
- Physical warehouse robotics or IoT sensor integration
- Multiple IRIS instances, clustering, or HA
- Real customer or supplier PII in demo data (CrunchCo mock data only)
- Payments, invoicing, or financial transactions
- Anything blocking >2 hours — cut it
- Redesigning the IRIS data model (must use CrunchCo dataset as-is via setup.sh)

---

## 4. Users & Personas

**Primary persona — Sam, warehouse manager at CrunchCo Distribution**
- Not technical; needs a single screen, no jargon, clear status indicators
- Uses the dashboard Monday morning to triage: late suppliers, expiring lots, humidity issues
- Needs to trust the data snapshot date (11 Dec 2026 = "today")

**Secondary persona — Contest judges**
- Evaluate on Complexity, Clarity of Instructions, Developer Experience, Applicability, Usability
- Need to reproduce from a clean clone; README TL;DR + step-by-step install must work

**Actor — Warehouse operator (SCO system user)**
- IRIS authenticated user with warehouse-scoped access; cannot see/modify other customers' or suppliers' data

---

## 5. User Stories & Acceptance Criteria

### Story 1: Supplier Performance KPI
**As a** warehouse manager,  
**I want to see on-time delivery KPI by supplier from POs and supply shipments,  
**So that** I know which suppliers are late.

**Given** the CrunchCo dataset is loaded via setup.sh  
**When** I open the Supplier Performance KPI cube/KPI  
**Then** I see each supplier's on-time delivery rate computed from PO vs. supply shipment dates  
**And** the KPI is exposed as an IRIS Business KPI backed by an Analytics Cube  
**And** snapshot date 11 Dec 2026 is used as "today"

### Story 2: Next-Expiring Lot API
**As a** warehouse manager,  
**I want to query the next-expiring lot for an item via REST API,  
**So that** I can prioritize shipping stock before it expires.

**Given** an item identifier  
**When** I call the IRIS REST API endpoint  
**Then** I receive the in-stock lot with the nearest expiry date  
**And** expired lots are excluded  
**And** lots expiring within the next 3 weeks (from 11 Dec 2026 snapshot) are excluded  
**And** if no qualifying lot exists, I get a clear "none found" response

### Story 3: Humidity Alerts
**As a** warehouse manager,  
**I want to see warehouse humidity and an auto-created issue when humidity is high,  
**So that** I can protect inventory from moisture damage.

**Given** a mock humidity feed is available in the repo (no API key required)  
**When** humidity for the warehouse location exceeds the high threshold  
**Then** an issue is created in Issue Management  
**And** the dashboard reflects the current humidity status  
**And** an optional live weather source can be configured (not required for judging)

### Story 4: Warehouse Dashboard
**As a** warehouse manager,  
**I want one screen showing % expiring inventory, # late sales orders, total revenue by product, plus quick access to the three features,  
**So that** I can triage Monday morning in one view.

**Given** I am logged into the dashboard  
**When** I load the Warehouse Dashboard  
**Then** I see % expiring inventory, # late sales orders, total revenue by product  
**And** I can navigate to Supplier Performance KPI, Next-Expiring Lot API, and Humidity Alerts from the same screen  
**And** the Monday Brief layer surfaces: top late supplier, next-expiring lot, current humidity status, one recommended action

### Story 5: Monday Brief (distinctive layer)
**As a** warehouse manager,  
**I want a Monday-morning summary view,  
**So that** I can act immediately without digging through multiple screens.

**Given** I am on the dashboard  
**When** I open Monday Brief  
**Then** I see the single most important action for today based on the three features  
**And** it is not auto-reorder or unrelated functionality

---

## 6. Scope: In / Out

**In scope:**
- IRIS + Supply Chain Orchestrator on intersystems/supplychainorchestrator-community:2026.1-1.7.3
- CrunchCo dataset loaded via sc-developer-contest-setup setup.sh (data model NOT rebuilt)
- 4 official tasks: Supplier Performance KPI, Next-Expiring Lot API, Humidity Alerts, Warehouse Dashboard
- Monday Brief layer
- Public GitHub/GitLab repo, Open Exchange listing FIRST, then contest application
- English README (TL;DR, step-by-step clean-clone install, video/demo description, Bonus Table placeholder)
- Demo video ≤5 min OR detailed app description
- Workbench cubes/KPIs/dashboards exported as code in repo
- Bootstrap script complementing setup.sh (ownership 51773:51773, UnExpireUserPasswords, CSV remapping to SC_Data)
- Smoke test on FRESH Daytona sandbox from clean clone

**Out of scope:**
- Auto-reorder, gift basket builder, SMS/email, payments, robotics, HA/clustering
- Real PII/customer data
- Any feature blocking >2 hours
- Thin Workbench wrapper without exported code
- More than one app (max 3 submissions; plan ONE strong app, solo)

---

## 7. Timeline & Milestones

| Date | Milestone |
|------|-----------|
| Now – 6 Dec | Daytona sandbox up; Docker + SCO CE image; setup.sh + CrunchCo loaded; repo connected; Gate 0 passed |
| 7 Dec | Register contest; watch webinar (18:00 WAT); capture tech-bonus list; complete the contest survey; publish Open Exchange skeleton if needed |
| Mon 8 Dec | Task 1 — Supplier Performance KPI (Analytics Cube + Business KPI) |
| Tue 9 Dec | Task 2 — Next-Expiring Lot REST API (Embedded Python + tests) |
| Wed 10 Dec | Task 3 — Humidity Alerts (mock feed + issue creation) |
| Thu 11 Dec | Task 4 — Warehouse Dashboard |
| Fri 12 Dec | Monday Brief layer |
| Sat 13 Dec | README (TL;DR, install steps, Bonus Table placeholder) |
| Sun 14 Dec | Bootstrap script verification / smoke-test prep on fresh sandbox |
| Mon 15 Dec | Own-dataset bonus (humidity by warehouse zone, extending CrunchCo, not replacing it) and/or IPM packaging once tech-bonus post is out |
| 16 Dec | Export Workbench cubes/KPIs/dashboards as code |
| 17 Dec | Smoke test on FRESH sandbox from clean clone; fix blockers |
| 18 Dec | Backup demo video; README second review |
| 19 Dec | Code freeze candidate; final commit |
| 20 Dec | Last fixes; publish Open Exchange FIRST; apply to contest well before 05:59 WAT 21 Dec |
| 21–27 Dec | Developer Community article; demo video finalize; voting monitoring (no code changes) |
| 28 Dec | Voting ends 05:59 WAT |

---

## 8. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| IRIS/Docker setup fails on Daytona sandbox | Start Gate 0 immediately; use Community Edition image; document bootstrap script |
| CrunchCo data model complex | Do NOT rebuild; use setup.sh as-is; map CSV headers to SC_Data columns |
| Humidity live API key unavailable | Ship mock feed in repo; optional live source only |
| Testnet/faucet-style manual steps block automation | Flag as user-owned (registration, KYC if any, Open Exchange publish) with needed-by dates |
| Daytona sandbox wiped mid-build | Commit to GitHub often; rebuild from clean clone |
| 4 tasks too much for timeline | Cut Monday Brief first if needed; but default to all 4 tasks |
| Submission deadline missed | Submit well before 21 Dec 05:59 WAT; Open Exchange FIRST |

---

## 9. Security Requirements

**AuthN/AuthZ:**
- IRIS native authentication; users authenticate to IRIS instance
- Warehouse-scoped access: users see warehouse-level dashboard data only; no per-customer data exposure
- IDOR check: change lot/item ID in API URL, confirm no access to other items' data not owned/visible
- Session handling: IRIS session timeout defaults; logout available

**Data classification:**
- CrunchCo dataset (mock): public-by-design for hackathon demo; no PII
- No real customer, supplier, or financial data
- Warehouse humidity readings: internal operational data, not sensitive
- API input (item identifier): validated as expected format before query

**Input validation:**
- Next-Expiring Lot API: validate item parameter format; reject malformed input with clear error
- Humidity ingestion: validate numeric humidity values; reject out-of-range values
- No raw user input executed; no dynamic SQL from user input

**Rate limiting / abuse:**
- REST API: rate-limit per client/IP to prevent abuse (IRIS CSP or middleware)
- Mock humidity feed: read-only, no write exposure to warehouse systems

**STRIDE-lite:**
- Spoofing: IRIS auth prevents unauthenticated dashboard access
- Tampering: IRIS immutability/audit on supply chain data; dashboard is read-only view
- Repudiation: API calls logged; user actions attributable via IRIS audit
- Information disclosure: no PII in dashboard; warehouse-level aggregates only
- Denial of service: rate limits on API; mock feed is static file
- Elevation of privilege: IRIS roles restrict dashboard users to read-only where appropriate

**Deploy hygiene:**
- IRIS production mode on; verbose errors off
- No secrets in code; IRIS secure storage / env vars for any credentials
- `.gitignore` excludes any local env files before first commit

**Open security questions:**
- InterSystems-specific security rules — verify in full contest terms
- Whether Open Exchange requires additional security review — verify after registration

---

## 10. Open Questions & Decisions Needed

| Question | Owner | Needed By |
|----------|-------|-----------|
| Tech-bonus points/value — unknown until post published 7 Dec | Joseph | 7 Dec |
| Whether all 4 tasks strictly required vs "one or more" — default ALL 4 | Joseph | 8 Dec |
| Exact Open Exchange submission form URL — verify after registration | Joseph | 7 Dec |
| Whether video or detailed description strictly required — prepare both | Joseph | 14 Dec |
| Daytona sandbox credentials & Docker access confirmed | Joseph | 6 Dec |

---

## 11. Appendix: Links & Mocks

- InterSystems community post: https://community.intersystems.com/post/intersystems-programming-contest-holiday-rush-supply-chain
- sc-developer-contest-setup: https://github.com/isc-chlangle/sc-developer-contest-setup
- CONTEST_DESCRIPTION.md: https://github.com/isc-chlangle/sc-developer-contest-setup/blob/main/CONTEST_DESCRIPTION.md
- Open Exchange package: https://openexchange.intersystems.com/package/sc-developer-contest-setup
- Open Exchange contest: https://openexchange.intersystems.com/contest/50
- Required image: intersystems/supplychainorchestrator-community:2026.1-1.7.3

**Mocks:** CrunchCo dataset provided via setup.sh; mock humidity feed to be authored in repo (CSV/JSON). No UI mocks yet — Workbench-exported dashboard defines layout.

---

## Exit Criteria (PRD review-ready gate)

- [x] Problem stated in one paragraph
- [x] Goals are measurable (metrics named)
- [x] Every user story has acceptance criteria (5 stories)
- [x] Non-goals listed explicitly
- [x] Security section completed (all 6 STRIDE-lite questions answered)
- [x] Open questions listed with owners
- [ ] A developer could build this from the PRD alone

**Next:** Gate 0 on Daytona (setup.sh + CrunchCo + Workbench/SCO up from a clean clone). PRD and prebuild-plan are not a gate.