# monday-brief

**TL;DR:** A Monday-morning decision tool for Sam, warehouse manager at CrunchCo Distribution, built on InterSystems IRIS + Supply Chain Orchestrator (SCO) and SCO Workbench.

### Contest Tasks
1. **Supplier Performance KPI** — on-time delivery by supplier (`purchaseOrders` + `supplyShipments`).
2. **Next-Expiring Lot API** — Embedded Python / IRIS REST endpoint returning the next in-stock FEFO lot (skipping expired lots and lots expiring within 3 weeks of 11 Dec 2026).
3. **Humidity Alerts** — recorded mock humidity feed extending the official dataset, ingested via Data Integration + Business KPI + Issue Management.
4. **Warehouse Dashboard & Monday Brief** — Workbench cubes, KPIs, and dashboard (`% expiring inventory`, `# late sales orders`, `total revenue by product`, plus Tasks 1–3) paired with a Monday Brief layer.

> Install steps TBD after Gate 0.
