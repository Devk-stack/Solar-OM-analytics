# Solar O&M Analytics
### Where a 12-site solar fleet spends its maintenance budget, and what to fix first

> **Portfolio project. All data is synthetic,** generated to mirror real solar operations and maintenance (500,000 work orders, Jan 2024 – Nov 2026). Patterns are planted on purpose so the analysis has something real to find. Built with **Python, SQL (DuckDB), Excel pivots and Power BI (DAX)**.
>
> **See the Power BI dashboard:** [page screenshots](#power-bi-dashboard) · [full PDF](dashboard/Solar_OM_Executive_Dashboard.pdf) · [Power BI file (.pbix)](dashboard/Solar_OM_Executive_Dashboard.pbix)

---

## Executive summary

**The fleet spent $904M on maintenance over 2024–2026 and lost a further $61M of revenue to downtime. Cost is now rising: quarterly spend is up about 7% in 2026.** Four findings explain where the money goes:

1. **Two equipment types drive most of the cost.** Inverter faults and transformer failures are a quarter of all tickets but **62% of cost** and 83% of revenue lost. Soiling is the most common ticket but only 8% of cost.
2. **The 2026 increase comes from two sites.** Inverter faults at **Lone Star (TX) and Desert Sun (AZ) rose about 2.5x** in 2026, adding about $33M of inverter repair cost, while every other site fell. This points to a site-level cause (a bad equipment batch, heat stress or firmware), not a fleet-wide trend.
3. **One contractor is slower than everyone else.** **Apex Field Svcs takes 2.3 days** to close a ticket versus 1.7 days for every other crew, about 35% slower, at the same labor hours and cost per ticket. The delay is in response and scheduling, not the repair itself.
4. **One site leaves critical problems open.** **Prairie Wind (OK) takes 8.5 days** to close Critical tickets, about 2.8x the fleet norm, and has the most still open. Together with Lone Star, it accounts for 38% of all revenue lost.

**Recommendations** (framed as next steps; the data is synthetic):

| Priority | Action | Why |
|---|---|---|
| 1 | **Run a root-cause review of inverters at Lone Star and Desert Sun:** check model, batch, firmware and operating temperature, and claim warranty where it applies | About $33M of extra inverter cost in one year at two sites |
| 2 | **Put Apex Field Svcs on a response-time SLA,** or shift its volume to in-house crews | Same work, 35% slower; every extra day is lost generation |
| 3 | **Set a critical-ticket escalation rule at Prairie Wind** (for example, any Critical ticket open more than 3 days goes to the regional manager) | Critical tickets take 8.5 days there versus about 3 elsewhere |
| 4 | **Move inverters and transformers to condition-based maintenance** (thermal imaging, oil analysis, spares on site) | 62% of cost sits in these two categories |

---

## The findings

### 1. Inverters and transformers drive most of the cost
![Cost by issue type](charts/01_cost_by_issue.png)

### 2. Inverter faults spiked at two sites in 2026
![Inverter faults by site](charts/02_inverter_faults.png)

### 3. Fleet cost is rising as a result
![Quarterly cost](charts/03_quarterly_cost.png)

### 4. One contractor is consistently slower
![Crew speed](charts/04_crew_speed.png)

### 5. Critical tickets linger at Prairie Wind
![Critical backlog](charts/05_critical_backlog.png)

---

## Approach

| Step | What | Tool |
|---|---|---|
| 1. Generate | 500,000 work orders across 12 sites (1.4 GW), 7 issue types, 4 priorities and 5 crews, with cost, labor hours and MWh lost | Python (NumPy, pandas) |
| 2. Store | Load to a columnar database; build an analytics view with days-to-close, open status and revenue lost | DuckDB |
| 3. Analyse | 10 named SQL queries: KPIs, cost by site, issue, quarter and priority, year-over-year inverter faults, crew speed, critical backlog | SQL |
| 4. Pivot | Pivot-ready table (month × site × issue × priority × crew) and an Excel pivot workbook | SQL, Excel |
| 5. Report | 2-page Power BI dashboard (Executive Summary, Operations) with DAX measures | Power BI, DAX |

**Revenue lost** values lost MWh at an assumed **$45/MWh** PPA price.

### Power BI dashboard
Two pages, built in Power BI. **[Download the PDF](dashboard/Solar_OM_Executive_Dashboard.pdf)** or the **[Power BI file (.pbix)](dashboard/Solar_OM_Executive_Dashboard.pbix)**.

**Page 1 · Executive Summary:** KPI row, cost by issue type, inverter faults by site and year, quarterly cost, crew speed
![Power BI Executive Summary page](dashboard/01_executive_summary.png)

**Page 2 · Operations:** critical-ticket close time and revenue lost by site
![Power BI Operations page](dashboard/02_operations.png)

---

## Data dictionary

| Column | Meaning |
|---|---|
| `work_order` | Ticket ID |
| `opened`, `closed` | Dates; `closed` is empty for tickets still open at 30 Nov 2026 |
| `site`, `state`, `capacity_mw` | Solar site and its size |
| `issue_type` | Inverter Fault, Transformer, Tracker Failure, String Fault, Soiling/Cleaning, Vegetation, Comms Outage |
| `priority` | Low, Medium, High, Critical |
| `crew` | Three in-house crews and two contractors |
| `labor_hours`, `cost_usd` | Effort and cost of the repair |
| `mwh_lost` | Generation lost while the problem was open |

## Repository structure
```
src/generate_data.py   # builds the 500k-row dataset (reproducible, seed 42)
src/load_db.py         # loads it into DuckDB and creates the analytics view
src/run_sql.py         # runs every query, exports CSVs, results.json and the pivot workbook
src/make_charts.py     # renders the charts in this README
sql/analysis.sql       # named analysis queries
sql/pivot_ready.sql    # pivot-ready table for Excel and Power BI
out/                   # query results and pivots.xlsx
charts/                # README charts
dashboard/             # Power BI dashboard: .pbix file, PDF export and page images
```

## How to run
```bash
pip install -r requirements.txt
python src/generate_data.py   # writes data/work_orders.csv (500k rows, ~50 MB)
python src/load_db.py
python src/run_sql.py
python src/make_charts.py
```
The raw data file is not committed; the generator rebuilds it identically.

## Caveats
- All data is synthetic and patterns are planted; the numbers illustrate the method, not a real fleet.
- Revenue lost uses a flat $45/MWh price; real losses depend on PPA terms and market prices.
- 2026 covers January to November only, so 2026 totals understate a full year.

---
*Dev Kandala · [LinkedIn](https://www.linkedin.com/in/devnath-kandala) · [GitHub](https://github.com/devk-stack)*
