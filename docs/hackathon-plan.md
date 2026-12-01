# InterSystems Programming Contest: Holiday Rush Supply Chain — Hackathon Plan
Source: guidelines-summary.md (official InterSystems sources)
Captured: 1 December 2026 (WAT, UTC+01:00)


## One-Sentence Pitch (PROPOSED — confirm or replace)
A CrunchCo warehouse dashboard on InterSystems IRIS + Supply Chain Orchestrator that shows Sam, on Monday morning, which suppliers are late, which lot expires next, and whether warehouse humidity is critical — all on one screen.

## Demo Promise
Open the Warehouse Dashboard on a fresh IRIS sandbox: see % expiring inventory, # late sales orders, total revenue by product; run Next-Expiring Lot API for an item; see the latest humidity alert; verify the Supplier KPI — all from Sam's Monday-morning view, under 60 seconds.

## Stack Decision
- **InterSystems IRIS / IRIS for Health** + **Supply Chain Orchestrator** (mandated)
- Docker image: intersystems/supplychainorchestrator-community:2026.1-1.7.3 (mandated)
- Starter: sc-developer-contest-setup / setup.sh + CrunchCo dataset (mandated — do not rebuild data model)
- Language: ObjectScript or Embedded Python (Embedded Python preferred for lot API + tests)
- Frontend: IRIS Dashboard / Workbench-exported cubes, KPIs, dashboards (exported as code)
- Hosting: Daytona Linux sandbox (eu, up to 4 vCPU / 8 GiB / 10 GiB), Docker. Build code in Antigravity on laptop. Push to GitHub often.

## MoSCoW Scope

**Must have (≤5 — mapped to official tasks)**
1. Repo public on GitHub, public Open Exchange listing, IRIS + SCO image running via setup.sh + CrunchCo data
2. Supplier Performance KPI (Analytics Cube + Business KPI): on-time delivery by supplier from POs + supply shipments
3. Next-Expiring Lot API (IRIS REST API): input item → return in-stock lot expiring next; skip expired + lots expiring within 3 weeks
4. Humidity Alerts (Data Integration + Business KPI + Issue Management): ingest warehouse humidity (mock feed in repo + optional live source), create issue when high
5. Warehouse Dashboard (one screen): % expiring inventory, # late sales orders, total revenue by product + links to the three features above

**Should have**
- Monday Brief layer (Sam's Monday-morning summary: top late supplier, next-expiring lot, current humidity status, one action)
- Bootstrap script complementing setup.sh (ownership 51773:51773, UnExpireUserPasswords, CSV header remapping to SC_Data)
- Smoke test on a FRESH sandbox from a clean clone
- README (English, TL;DR, install steps, video or description, Bonus Table placeholder)

**Won't have (explicitly out of scope)**
- Auto-reorder or unrelated features
- Anything blocking >2 hours — cut it
- Thin Workbench wrapper without exported code
- Real customer/supplier data (mock/CrunchCo only)

## Build Rules
- Commit early and often; one branch (`main`); no long-lived feature branches
- Deploy on day one (IRIS + SCO hello-world via setup.sh + CrunchCo data)
- No performance gold-plating; no "we might need this later"
- If a feature blocks >2 hours, cut it
- Record backup demo video before polish (live demos fail)
- No secrets in code; IRIS secure storage / env vars only
- Export Workbench cubes/KPIs/dashboards as code in repo

## Pitch Outline (3 minutes)
1. Problem (30s) — Sam, warehouse manager, faces late suppliers, expiring stock, humidity damage on Monday morning
2. Demo (90s) — Warehouse Dashboard: % expiring inventory, late orders, revenue by product; Next-Expiring Lot API; humidity alert; supplier KPI
3. How it works (30s) — InterSystems IRIS + Supply Chain Orchestrator, Embedded Python lot API, exported Workbench cubes/KPIs/dashboards
4. What's next / ask (30s) — Monday Brief, community voting, tech bonus

## Submission Checklist
- [ ] Repo public on GitHub (open source)
- [ ] Open Exchange listing published FIRST, then contest application
- [ ] README (English) on GitHub AND Open Exchange, same content: TL;DR, step-by-step install on clean clone, video demo link OR detailed app description, Bonus Table placeholder
- [ ] Fully functional app: 4 tasks + Monday Brief
- [ ] Docker image intersystems/supplychainorchestrator-community:2026.1-1.7.3
- [ ] setup.sh + CrunchCo dataset used (data model not rebuilt)
- [ ] Workbench cubes/KPIs/dashboards exported as code in repo
- [ ] Bootstrap script: ownership 51773:51773, UnExpireUserPasswords, CSV remapping to SC_Data
- [ ] Smoke test passed on FRESH sandbox from clean clone
- [ ] Demo video (≤5 min, Joseph narrating, Sam's Monday morning) OR detailed app description
- [ ] Submitted before 21 Dec 2026, 05:59 WAT
- [ ] Max 3 submissions — plan ONE strong app, solo

## Security Notes
- No secrets in code; IRIS secure storage / env vars only
- No hardcoded credentials in demo data or frontend
- Input validation on REST API (lot API item parameter)
- AuthZ boundary: dashboard data is warehouse-level, not per-customer; no real customer/supplier data in demo (mock/CrunchCo only)
- Deploy hygiene: IRIS production mode on, verbose errors off
- Open: InterSystems-specific security rules — verify in full contest terms

## Open Questions (flagged)
- Tech-bonus points/value — unknown until post published 7 Dec. Add Bonus Table to README after.
- Whether all 4 tasks are strictly required vs "one or more" — default to ALL 4.
- Exact Open Exchange submission form URL — verify after registration opens 7 Dec.
- Whether video or description is strictly required — prepare both.

## Exit Criteria (gate before coding)
- [x] Demo promise written in one sentence
- [x] Guidelines captured: guidelines-summary.md written (open questions flagged)
- [ ] PRD (prd-author) — NOT required for this hackathon
- [ ] Architecture + security plan (prebuild-plan) — NOT required for this hackathon
- [ ] Must-have list ≤ 5 items; won't-have explicit
- [ ] Stack chosen (IRIS + SCO, mandated)
- [ ] Schedule written with times: hackathon-schedule.md
- [ ] Security questions answered or flagged
- [ ] Gate 0: Daytona sandbox up, Docker + SCO CE image running, setup.sh + CrunchCo data loaded, repo scaffolded — MUST PASS before coding