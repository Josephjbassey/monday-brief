# Pre-Build Plan — CrunchCo Holiday Rush Supply Chain (InterSystems Programming Contest)
**Source PRD:** /mnt/Development/Linux/hackathon/intersystems-holiday-rush-2026/prd.md  
**Date:** 1 December 2026 (WAT, UTC+01:00)  
**Status:** Draft — not a gate. Coding may start after Gate 0.

---

## Step 1 — Requirements Recap

| Item | From PRD |
|------|----------|
| Problem | Sam (warehouse manager) faces late suppliers, expiring stock, humidity damage; needs a Monday-morning dashboard on IRIS + SCO |
| Users | Sam (warehouse manager), warehouse operator, contest judges |
| Goals | IRIS + SCO app on mandated image; 4 official tasks + Monday Brief; demo video ≤5 min; Open Exchange FIRST then contest; submit before 21 Dec 05:59 WAT |
| Non-goals | Auto-reorder, gift basket builder, SMS/email, payments, robotics, HA/clustering, real PII, >2-hour-blocking features |
| Mandated image | intersystems/supplychainorchestrator-community:2026.1-1.7.3 |
| Mandated starter | sc-developer-contest-setup / setup.sh + CrunchCo dataset (data model NOT rebuilt) |
| Environment | Daytona Linux sandbox (eu, 4 vCPU / 8 GiB / 10 GiB); build in Antigravity on laptop; Docker must work |
| Language | ObjectScript or Embedded Python (Embedded Python preferred for lot API + tests) |

---

## Step 2 — Architecture & Component Map

### Components

| Component | Responsibility | Location |
|-----------|---------------|----------|
| InterSystems IRIS + SCO | Mandated testbed; hosts CRUD, cubes, KPIs, dashboards, REST API | Daytona Linux sandbox via Docker |
| IRIS Analytics Cube | Multidimensional cube over CrunchCo supply chain data (POs, shipments, inventory, lots, sales orders) | IRIS namespace |
| IRIS Business KPI | On-time delivery by supplier (Task 1) | IRIS namespace |
| IRIS REST API | Next-Expiring Lot lookup (Task 2) | IRIS web application |
| Data Integration / Business Service | Humidity ingestion — mock feed (primary) + optional live weather source (Task 3) | IRIS production |
| IRIS Business KPI + Issue Management | Humidity threshold check + issue creation when high (Task 3) | IRIS namespace |
| IRIS Dashboard | One screen: % expiring inventory, # late sales orders, revenue by product + links to Tasks 1–3 + Monday Brief (Task 4) | IRIS namespace, exported as code |
| Bootstrap script | Complements setup.sh: chown 51773:51773 external/dur, UnExpireUserPasswords, CSV header remapping to SC_Data | Repo root |
| GitHub repo | Open source; public; README TL;DR + install + video/description + Bonus Table placeholder | GitHub |

### Data Flow (text)

1. User provisions Daytona sandbox; runs setup.sh + bootstrap; CrunchCo data loads into IRIS
2. User builds (or imports pre-exported) Analytics Cubes over POs, supply shipments, inventory lots, sales orders
3. Business KPI reads cube data → computes on-time delivery % by supplier → exposed on dashboard
4. Embedded Python REST API (`/api/next-expiring-lot?item=X`) queries SCO inventory → filters expired + ≤3-weeks-expiry → returns nearest lot
5. Data Integration business service reads mock humidity feed (CSV/JSON in repo) → Business KPI checks threshold → Issue Management creates issue when high
6. Warehouse Dashboard (exported from Workbench as code) aggregates: % expiring inventory, # late sales orders, revenue by product; links to Tasks 1–3; Monday Brief surfaces top action
7. User pushes to GitHub; publishes Open Exchange FIRST; applies to contest before 21 Dec 05:59 WAT

### External Dependencies

- InterSystems IRIS Community Edition + SCO image: intersystems/supplychainorchestrator-community:2026.1-1.7.3 (mandated)
- CrunchCo dataset via sc-developer-contest-setup setup.sh (mandated)
- Mock humidity feed: authored in repo (no external API key)
- Optional live weather source: open-meteo or similar (optional, not required for judging)
- ObjectScript + Embedded Python (embedded Python for lot API + tests)
- GitHub (public repo); Open Exchange (listing)

---

## Step 3 — Tech Stack & Dependency Decisions

| Layer | Choice | Rationale |
|-------|--------|-----------|
| InterSystems IRIS + SCO | InterSystems IRIS + SCO | Mandated by hackathon rules |
| Docker image | intersystems/supplychainorchestrator-community:2026.1-1.7.3 | Mandated |
| Starter dataset | sc-developer-contest-setup / setup.sh + CrunchCo | Mandated; do not rebuild data model |
| Language | Embedded Python (lot API + tests), ObjectScript (cubes/KPIs/dashboards) | Embedded Python faster for Joseph; ObjectScript native to IRIS |
| Frontend | IRIS Dashboard / Workbench-exported cubes, KPIs, dashboards | Exported as code; not a thin Workbench wrapper |
| Database | IRIS native (single database) | Mandated platform; no Redis / external DB |
| Auth | IRIS native authentication + roles | Built into IRIS; no custom provider |
| Secrets | IRIS secure storage / env vars; never committed | Security requirement |
| Hosting | Daytona Linux sandbox (eu, 4 vCPU / 8 GiB / 10 GiB); Docker | Mandated environment; laptop has little RAM |
| Version control | GitHub (public) | Open source requirement |
| Submission | Open Exchange FIRST, then InterSystems contest portal | Mandated order |

### Third-party dependencies (minimal)

- None beyond IRIS/SCO platform and CrunchCo dataset
- Mock humidity feed authored in repo (no external package)
- Embedded Python standard library only

### Version pins

- IRIS image: intersystems/supplychainorchestrator-community:2026.1-1.7.3 (exact)
- IRIS version: 2026.1 (from image)

---

## Step 4 — Security Plan

### Threat Model (STRIDE-lite) — Top 3

| Threat | Scenario | Mitigation |
|--------|----------|------------|
| Tampering | Attacker modifies CrunchCo data or KPI results | IRIS immutability/audit; dashboard read-only view; data loaded via trusted setup.sh |
| Spoofing | Unauthorized user accesses dashboard or lot API | IRIS native auth; role-based access; IDOR check on lot API |
| Information disclosure | Attacker views other customers' or suppliers' data | Warehouse-scoped queries; no PII in dataset; mock data only |

### Authentication & Authorization

- IRIS native authentication (username/password)
- Role-based access: warehouse users read-only on dashboard/KPIs; admins can configure cubes/KPIs
- No self-registration; single warehouse context
- Session timeout: IRIS default

### Secrets Management

- All secrets in env vars or IRIS secure storage; never committed
- `.gitignore` excludes `.env` and any local credential files before first commit
- No rotation plan needed for MVP (demo-only, short timeframe)

### Data Classification & Handling

| Data | Classification | Location | Encryption |
|------|---------------|----------|------------|
| CrunchCo inventory/POs/shipments | Internal (mock demo data) | IRIS database | IRIS at-rest encryption (default) |
| Humidity readings | Internal operational | IRIS database | IRIS at-rest |
| API item parameter | Public input | IRIS REST API | In transit (HTTPS if exposed externally) |
| User passwords | Private | IRIS auth system | Hashed (IRIS default) |

### Input Validation

- Lot API: validate `item` parameter (expected format, length); reject malformed with 400
- Humidity ingestion: validate numeric value; reject out-of-range (e.g., <0 or >100%)
- CSV upload: remap headers to SC_Data column names; validate row count
- No raw user input executed; no dynamic SQL from user input

### Dependency Scanning

- No external npm/pypi dependencies beyond IRIS platform and stdlib
- `pip audit` not applicable (no pip packages beyond stdlib); ObjectScript has no package audit equivalent
- Pin: IRIS image tag pinned to :2026.1-1.7.3

### Deployment Security

- IRIS production mode on; verbose errors off
- HTTPS if exposing externally (IRIS web server)
- Security headers: standard IRIS headers
- Least-privilege: dashboard users read-only; KPI/cube configuration restricted

### Incident Response

- Logs: IRIS audit log + business service logs (local files)
- Leaked secret: rotate IRIS credentials; redeploy IRIS instance if compromised
- Testnet/sandbox outage: rebuild from clean clone + setup.sh + bootstrap

### Manual Human-Action Dependencies (open blockers)

| Item | Owner | Needed By |
|------|-------|-----------|
| Register on InterSystems contest portal | Joseph (user) | 7 Dec 06:00 WAT |
| Watch kick-off webinar or recording | Joseph (user) | 7 Dec 18:00 WAT |
| Daytona sandbox credentials & Docker access confirmed | Joseph | 6 Dec |
| Publish on Open Exchange FIRST, then apply to contest | Joseph (user) | Before 21 Dec 05:59 WAT |
| Record demo video (≤5 min, Joseph narrating) | Joseph (user) | 18 Dec |
| Write Developer Community article | Joseph (user) | 21–27 Dec |
| Check tech-bonus post on 7 Dec; add Bonus Table | Joseph (user) | 7 Dec |

---

## Step 5 — Task Breakdown & Milestones (≤2-day tickets)

| ID | Ticket | Estimate | Dependencies | Critical Path | Definition of Done |
|----|--------|----------|--------------|---------------|-------------------|
| T1 | Install Docker; pull SCO CE image; docker run hello-world | 0.5d | — | Yes | `docker run` succeeds |
| T2 | Run setup.sh + CrunchCo dataset; confirm Workbench/SCO up | 1d | T1 | Yes | Data loaded; Workbench accessible |
| T3 | Fix CE gotchas (51773:51773, UnExpireUserPasswords, CSV remapping) | 0.5d | T2 | Yes | Bootstrap script works on fresh clone |
| T4 | Scaffold GitHub repo; `.gitignore` + secrets template | 0.5d | — | Yes | Repo public; first commit |
| T5 | Task 1: Supplier Performance KPI (Analytics Cube + Business KPI) | 1.5d | T2 | Yes | On-time delivery % by supplier visible |
| T6 | Task 2: Next-Expiring Lot REST API (Embedded Python) + tests | 1.5d | T2 | Yes | API returns nearest in-stock lot; excludes expired + ≤3wk |
| T7 | Task 3: Humidity Alerts (mock feed + issue creation) | 1.5d | T2 | Yes | Issue created when humidity high; mock feed in repo |
| T8 | Task 4: Warehouse Dashboard (one screen) | 1.5d | T5, T6, T7 | Yes | % expiring inventory, # late orders, revenue by product |
| T9 | Monday Brief layer | 1d | T8 | Yes | Monday-morning summary view |
| T10 | Export Workbench cubes/KPIs/dashboards as code | 0.5d | T5, T6, T7, T8 | Yes | Cube/KPI/dashboard definitions in repo |
| T11 | Bootstrap script | 0.5d | T3 | Yes | Fresh clone runs setup.sh + bootstrap |
| T12 | README (English): TL;DR, install steps, Bonus Table placeholder | 0.5d | T10 | Yes | README complete on GitHub |
| T13 | Demo video (≤5 min, Joseph narrating, Sam's Monday morning) | 0.5d | T8, T9 | Yes | Video recorded; uploaded |
| T14 | Smoke test on FRESH sandbox from clean clone | 0.5d | T11, T12 | Yes | Clean clone builds; all 4 tasks work |
| T15 | Open Exchange listing publish FIRST | 0.5d | T12, T14 | Yes | Listing live on Open Exchange |
| T16 | Contest application submit | 0.5d | T15 | Yes | Submitted before 21 Dec 05:59 WAT |
| T17 | Developer Community article | 0.5d | T14 | Yes | Article published |
| T18 | Bonus Table (after tech-bonus post 7 Dec) | 0.25d | — | No | Bonus Table in README if applicable |

**Total estimate:** ~13.25 days + 25% contingency ≈ 16.5 days
**Available:** Now (1 Dec) → 20 Dec ≈ 20 days

**Milestones:**
- M1 (6 Dec): Gate 0 passed — sandbox up, SCO running, CrunchCo loaded, repo created
- M2 (13 Dec): All 4 tasks + Monday Brief working on local sandbox
- M3 (17 Dec): Fresh-clone smoke test passed; backup video recorded
- M4 (20 Dec): Open Exchange published; contest submitted before 05:59 WAT 21 Dec

---

## Step 6 — Rollback & Monitoring

**Rollback:**
- IRIS code: `git revert` + redeploy previous commit; IRIS data unchanged (schema changes additive only)
- Config: `.env` changes reverted via git; restart IRIS

**Health checks:**
- IRIS health endpoint: `/csp/sys/UtilHome.csp` or equivalent returns 200 if IRIS + SCO reachable
- No external alerting for MVP; logs reviewed manually during hackathon window

**Alerting thresholds:** None for MVP (single developer, short timeframe). If IRIS RPC fails >5 minutes during demo, switch to mocked path.

---

## Step 7 — Pre-Build Gate

- [x] Architecture + data flow documented
- [x] Tech stack chosen with rationale
- [x] Security section complete (all 8 areas answered; manual human-actions flagged)
- [x] Task breakdown with critical path (18 tickets)
- [x] Milestones + definition of done
- [x] Rollback + monitoring plan

**Open blockers:**
- Daytona sandbox access — Joseph must provision before 6 Dec
- Open Exchange submission URL — verify after 7 Dec registration
- Tech-bonus points — unknown until 7 Dec post

**Next:** Gate 0 on Daytona, then Task 1. No sign-off required.