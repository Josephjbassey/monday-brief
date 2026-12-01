# Security Checklist — CrunchCo Holiday Rush Supply Chain (InterSystems Programming Contest)
**Source:** prebuild-plan.md Step 4  
**Date:** 1 December 2026 (WAT, UTC+01:00)  
**Status:** Draft

Each item: `resolved` = addressed in plan/code, `blocker` = cannot build without resolution, `open` = flagged, decision pending.

| # | Security Area | Question | Answer / Status |
|---|--------------|----------|-----------------|
| 1 | Threat model (STRIDE-lite) | Top 3 threats identified? | **resolved** — Tampering, Spoofing, Info disclosure (see prebuild-plan.md) |
| 2 | Authentication | Who can access vault/features? | **resolved** — IRIS native cookie auth required for dashboard actions |
| 3 | Authorization | Can users view/edit others' data? | **resolved** — Warehouse-scoped queries; IDOR check planned |
| 4 | Session handling | Login/logout, session timeout | **resolved** — IRIS default session auth; logout available |
| 5 | Secrets management | Where do API keys/credentials live? | **resolved** — IRIS secure storage / env vars; never in code |
| 6 | Secret rotation | Plan if a secret leaks? | **open** — Rotate IRIS credentials + redeploy (demo-only, no formal cadence) |
| 7 | Data classification | Public vs private data? | **resolved** — CrunchCo mock data is internal by design; no PII in dashboard |
| 8 | PII handling | Any PII collected/stored? | **resolved** — No PII; mock CrunchCo supply chain data only; no real customer/supplier data |
| 9 | Input validation | Every boundary validated? | **resolved** — Lot API item format; humidity numeric range; CSV header remapping to SC_Data |
| 10 | File upload limits | Type + size enforced? | **resolved** — CSV uploads validated; type + size limits enforced |
| 11 | Rate limiting | Abuse story for API endpoints? | **resolved** — IRIS rate limiting planned on REST API |
| 12 | Dependency scanning | `pip audit` / IRIS package audit cadence? | **open** — Run once before submission; pin image version |
| 13 | Deploy security | HTTPS, DEBUG off, headers? | **resolved** — IRIS production mode on; verbose errors off; HTTPS if exposed externally |
| 14 | Error messages | Verbose errors disabled in prod? | **resolved** — No verbose errors in deployed app |
| 15 | AuthZ credentials | IRIS credentials handled safely? | **resolved** — IRIS native auth; credentials in IRIS secure storage / env vars only |
| 16 | Incident response | Logs, who gets paged, leak response? | **resolved** — Local IRIS audit logs; rotate secrets; redeploy instance if compromised |
| 17 | Demo data | Real user data in demo? | **resolved** — Mock CrunchCo supply chain data only; no real financial data |
| 18 | IRIS-specific rules | InterSystems contest security/data clauses? | **open** — Verify in full contest terms before submitting |
| 19 | Manual human actions | Registration, KYC, Open Exchange publish — owners identified? | **resolved** — Joseph (user); needed-by dates listed in prebuild-plan.md |

**Gate decision:** Items 6, 12, 18 are `open` but not blockers for starting code. Item 18 must be resolved before Open Exchange / InterSystems contest submission. All `resolved` items are addressed in prebuild-plan.md.