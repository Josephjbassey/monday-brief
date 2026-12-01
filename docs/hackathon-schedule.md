# InterSystems Programming Contest: Holiday Rush Supply Chain — Schedule
All times WAT (UTC+01:00). Registration opens 7 Dec 2026, 06:00 WAT. Code deadline: 21 Dec 2026, 05:59 WAT. Voting ends 28 Dec 2026, 05:59 WAT. Submit early.

## Pre-Start / Gate 0 — Now → 6 Dec (no feature work until this passes)
- Build code in Antigravity on laptop. Test on Daytona Linux sandbox (eu, up to 4 vCPU / 8 GiB / 10 GiB storage). Docker must work. Push to GitHub often; sandbox can stop or be wiped.
- Docker: pull intersystems/supplychainorchestrator-community:2026.1-1.7.3; docker run hello-world
- Run official sc-developer-contest-setup / setup.sh; load CrunchCo dataset; confirm Workbench + SCO come up
- Fix CE gotchas: external/dur ownership 51773:51773 before first compose up; UnExpireUserPasswords in %SYS if passwords expired; CSV header remapping to SC_Data column names
- Scaffold public GitHub repo; `.gitignore` + secrets template before first commit
- Write bootstrap script if setup.sh is not enough
- Gate: FRESH sandbox from clean clone runs setup.sh + loads CrunchCo + Workbench/SCO up. No feature work until this passes.

## 7 Dec — Register & Learn
- Register for contest on InterSystems portal (opens 06:00 WAT)
- Watch kick-off webinar 18:00 WAT (or recording)
- Copy official tech-bonus list into plan; add Bonus Table placeholder to README
- Complete the contest survey
- Publish skeleton on Open Exchange if needed (publish FIRST, then apply to contest)

## 8–19 Dec — Build the Four Tasks + Monday Brief
- Mon 8 Dec: Task 1 — Supplier Performance KPI (Analytics Cube + Business KPI): on-time delivery by supplier from POs + supply shipments
- Tue 9 Dec: Task 2 — Next-Expiring Lot API (Embedded Python REST API preferred, with tests): input item → return in-stock lot expiring next; skip expired + lots expiring within 3 weeks
- Wed 10 Dec: Task 3 — Humidity Alerts (Data Integration + Business KPI + Issue Management): mock weather feed in repo + optional live source; create issue when humidity high
- Thu 11 Dec: Task 4 — Warehouse Dashboard: one screen with % expiring inventory, # late sales orders, total revenue by product + links to three features
- Fri 12 Dec: Monday Brief layer — Sam's Monday-morning summary (top late supplier, next-expiring lot, current humidity status, one action). Cut anything >2 hours.
- Sat 13 Dec: README (English): TL;DR, step-by-step install on clean clone, video link OR app description, Bonus Table placeholder
- Sun 14 Dec: Bootstrap script verification / smoke test prep on fresh sandbox
- Mon 15 Dec: Own-dataset bonus (humidity by warehouse zone, extending CrunchCo, NOT replacing official data) and/or IPM packaging once the tech-bonus post is out
- Tue 16 Dec: Export Workbench cubes/KPIs/dashboards as code in repo
- Wed 17 Dec: Smoke test on FRESH sandbox from clean clone; fix blockers
- Thu 18 Dec: Backup demo video (≤5 min, Joseph narrating, Sam's Monday morning — not code walkthrough)
- Thu 18 Dec (evening): Second review of README install steps on clean clone
- Fri 19 Dec: Code freeze candidate. Final smoke test. Commit all to main.

## 20 Dec — Submit (hard deadline 21 Dec, 05:59 WAT)
- Last code fixes only. No new features.
- Publish/update on Open Exchange FIRST
- Apply to contest well before 05:59 WAT on 21 Dec
- Confirm submission received

## 21–27 Dec — Voting & Articles (no code changes)
- Write Developer Community article on SCO or SCO Workbench
- Finalize demo video if not done
- Monitor voting; respond to community comments
- Voting ends 28 Dec 2026, 05:59 WAT

## Daily Gate Rule (8–19 Dec)
Each day ends with: committed to main + IRIS + SCO reachable + one-line demo-ready note. If a day ends without a demo-ready increment, cut scope.

## Critical User-Owned Steps (cannot be automated)
1. Register on InterSystems portal (7 Dec, 06:00 WAT)
2. Watch kick-off webinar (7 Dec, 18:00 WAT) or recording
3. Publish on Open Exchange FIRST, then apply to contest (before 21 Dec, 05:59 WAT)
4. Record demo video (≤5 min, Joseph narrating, Sam's Monday morning)
5. Write Developer Community article
6. Check tech-bonus post on 7 Dec; add Bonus Table to README

## Open Questions (flagged)
- Tech-bonus points/value — unknown until post published 7 Dec.
- Whether all 4 tasks are strictly required vs "one or more" — default to ALL 4.
- Exact Open Exchange submission form URL — verify after registration opens 7 Dec.