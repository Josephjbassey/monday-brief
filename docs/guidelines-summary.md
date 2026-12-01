# InterSystems Programming Contest: Holiday Rush Supply Chain — Guidelines Summary
Sources:
- https://community.intersystems.com/post/intersystems-programming-contest-holiday-rush-supply-chain
- https://github.com/isc-chlangle/sc-developer-contest-setup
- https://github.com/isc-chlangle/sc-developer-contest-setup/blob/main/CONTEST_DESCRIPTION.md
- https://openexchange.intersystems.com/contest/50
Captured: 1 December 2026 (WAT, UTC+01:00)

## Event
- Name: InterSystems Programming Contest — Holiday Rush Supply Chain
- Organizer: InterSystems
- Platform: InterSystems IRIS or IRIS for Health + Supply Chain Orchestrator (SCO)
- Required Docker image: intersystems/supplychainorchestrator-community:2026.1-1.7.3
- Starter: https://github.com/isc-chlangle/sc-developer-contest-setup (setup.sh + CrunchCo dataset)
- Open Exchange contest page: https://openexchange.intersystems.com/contest/50

## Mission
Sam is warehouse manager at CrunchCo Distribution. Help her with late suppliers, expiring stock, and warehouse humidity. Judges ask: would Sam use this on a Monday morning in December? Data snapshot date is Friday 11 Dec 2026 — treat that as "today" for expiration and lateness unless InterSystems says otherwise.

## Four Required Tasks (must implement ALL)
1. **Supplier Performance KPI** — Analytics Cube + Business KPI. On-time delivery by supplier from POs and supply shipments.
2. **Next-Expiring Lot API** — SCO inventory data + IRIS REST API. Input: item. Return the in-stock lot that expires next. Skip expired lots and lots expiring within the next 3 weeks.
3. **Humidity Alerts** — Data Integration + Business KPI + Issue Management. Ingest humidity for warehouse location from a weather source. Create an issue when humidity high. Prefer a recorded/mock feed in repo (judges run with no API key), plus optional live source.
4. **Warehouse Dashboard** — Analytics Cube + Business KPI + Dashboard. One screen: % expiring inventory, # of late sales orders, total revenue by product, plus the three features above.

## Extra Layer (one only)
- **Monday Brief** — a distinctive Monday-morning view so the app is not just a checklist.
- Do NOT add auto-reorder or unrelated features. Cut anything blocking >2 hours.

## Hard Rules
- Docker image MUST be intersystems/supplychainorchestrator-community:2026.1-1.7.3
- Start from sc-developer-contest-setup / setup.sh and CrunchCo dataset. Do NOT rebuild the data model.
- App must be original and fully functional. Not a thin wrap of Workbench. Workbench is fine for building cubes/KPIs/dashboards if exported as code in repo.
- Publish on Open Exchange FIRST, then apply to contest. Max 3 submissions. Plan ONE strong app. Solo.
- README in English on BOTH GitHub and Open Exchange, same content, TL;DR at top, step-by-step install on clean clone. Include video OR detailed description. Include Bonus Table once tech-bonus post is out.
- CE gotchas: external/dur ownership 51773:51773 before first compose up; default passwords may be expired (UnExpireUserPasswords in %SYS); CSV headers may need remapping to SC_Data column names. Ship our own bootstrap if setup.sh is not enough.

## Prizes
- Expert: 1st $4,000, 2nd $3,000, 3rd $1,500, 4th $500, 5th $300, 6–10th $100 each
- Community: 1st $600, 2nd $400, 3rd $100
- Freshmen: 1st $600, 2nd $400, 3rd $100 (≤5 prior contests, never top 3)

## Judging Criteria
Complexity, Clarity of Instructions, Developer Experience, Applicability, Usability.

## Key Dates (WAT = UTC+01:00)
- Registration opens: Mon 7 Dec 2026, 06:00 WAT
- Kick-off webinar: Mon 7 Dec 2026, 18:00 WAT (watch live or recording)
- Data snapshot / "today": Fri 11 Dec 2026
- Code/update deadline: 20 Dec 2026, 23:59 ET = **21 Dec 2026, 05:59 WAT** — NO code changes after this
- Voting: 21–27 Dec 2026, ends **28 Dec 2026, 05:59 WAT**
- Tech-bonus post: check 7 Dec; add Bonus Table to README once published

## Bonuses (plan for; claim only after tech-bonus post is out)
- Own dataset (extend CrunchCo, e.g. humidity by warehouse zone — do not replace official data)
- Survey
- Demo video ≤5 min, narrated by Joseph, showing Sam's Monday morning (not a code walkthrough)
- Developer Community article on SCO or SCO Workbench
- Technology bonus (Docker, IPM/ZPM, Embedded Python, online demo, BI, etc.) — placeholder in README until post is out

## Environment (non-negotiable)
- Do NOT install IRIS on laptop (little RAM). Build code in Antigravity on laptop. Test on Daytona Linux sandbox (eu, up to 4 vCPU / 8 GiB / 10 GiB storage). Docker must work. Push to GitHub often; sandbox can stop or be wiped.
- Prefer Embedded Python where faster for Joseph, especially the lot API, with tests.

## Open Questions
- Tech-bonus points/value — unknown until post is published on 7 Dec.
- Whether all 4 tasks are strictly required vs "one or more" — default to doing ALL 4.
- Exact submission form URL on Open Exchange — verify after registration opens.