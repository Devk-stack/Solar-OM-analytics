"""Generate a synthetic solar fleet O&M work-order dataset (500k rows).

Planted patterns (so the analysis has real findings):
  * Inverter faults at Lone Star (TX) and Desert Sun (AZ) rise sharply in 2026.
  * Transformer failures are rare but dominate cost.
  * Contractor 'Apex Field Svcs' closes tickets ~35% slower than in-house crews.
  * Critical tickets at Prairie Wind (OK) have the longest backlog.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 500_000

SITES = {  # site: (state, MW)
    "Desert Sun": ("AZ", 120), "Lone Star": ("TX", 200), "Golden Valley": ("CA", 150),
    "Sunshine Coast": ("FL", 90), "Mesa Ridge": ("NV", 110), "Prairie Wind": ("OK", 180),
    "Red Rock": ("UT", 95), "High Plains": ("CO", 130), "Bayou Solar": ("LA", 85),
    "Piedmont": ("NC", 70), "Blue Ridge": ("VA", 60), "Great Lakes": ("MI", 75),
}
ISSUES = {  # issue: (mean hrs, sd, mean cost, freq weight, MWh lost per hr per 100MW)
    "Inverter Fault": (14, 5, 3200, 18, 3.0),
    "Soiling/Cleaning": (4, 1.5, 600, 25, 0.3),
    "Tracker Failure": (9, 3, 1800, 14, 1.2),
    "String Fault": (7, 2.5, 1100, 16, 1.5),
    "Vegetation": (5, 2, 500, 12, 0.2),
    "Comms Outage": (3, 1, 400, 10, 0.1),
    "Transformer": (30, 10, 9000, 5, 6.0),
}
PRIORITY = ["Low", "Medium", "High", "Critical"]
P_W = [0.30, 0.40, 0.22, 0.08]
P_MULT = {"Low": 0.7, "Medium": 1.0, "High": 1.3, "Critical": 1.8}
CREWS = ["In-house North", "In-house South", "In-house West", "Apex Field Svcs", "SunCare Partners"]

site_names = list(SITES)
issue_names = list(ISSUES)

days = (pd.Timestamp("2026-11-30") - pd.Timestamp("2024-01-01")).days
opened = pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, days, N), unit="D")
site = rng.choice(site_names, N, p=np.array([1.2, 1.6, 1.3, 1.0, 1.0, 1.4, 0.9, 1.1, 0.8, 0.7, 0.6, 0.7]) / 12.3)
issue_w = np.array([ISSUES[i][3] for i in issue_names], float)

# issue mix: boost inverter faults at TX/AZ in 2026
issue = np.empty(N, dtype=object)
base_p = issue_w / issue_w.sum()
issue[:] = rng.choice(issue_names, N, p=base_p)
hot = (np.isin(site, ["Lone Star", "Desert Sun"])) & (opened >= "2026-01-01")
boost = rng.random(N) < 0.35
issue[hot & boost] = "Inverter Fault"

priority = rng.choice(PRIORITY, N, p=P_W)
crew = rng.choice(CREWS, N, p=[0.22, 0.22, 0.2, 0.2, 0.16])

mean_h = np.array([ISSUES[i][0] for i in issue]); sd_h = np.array([ISSUES[i][1] for i in issue])
mean_c = np.array([ISSUES[i][2] for i in issue]); mwh_rate = np.array([ISSUES[i][4] for i in issue])
mult = np.array([P_MULT[p] for p in priority])
mw = np.array([SITES[s][1] for s in site])

hours = np.clip(rng.normal(mean_h, sd_h), 0.5, None).round(1)
cost = (mean_c * mult * rng.uniform(0.7, 1.3, N)).round(0)
# Apex is slower
speed = np.where(crew == "Apex Field Svcs", 1.35, 1.0)
days_to_close = np.maximum(0, np.round(hours / 8 * rng.uniform(0.5, 2.5, N) * speed * mult)).astype(int)
# Prairie Wind criticals linger
pw = (site == "Prairie Wind") & (priority == "Critical")
days_to_close[pw] = days_to_close[pw] + rng.integers(3, 9, pw.sum())
mwh_lost = (mw / 100 * mwh_rate * hours * rng.uniform(0.5, 1.5, N) * mult / 10).round(2)

df = pd.DataFrame({
    "work_order": np.arange(100001, 100001 + N),
    "opened": opened.normalize(),
    "closed": opened.normalize() + pd.to_timedelta(days_to_close, unit="D"),
    "site": site,
    "state": [SITES[s][0] for s in site],
    "capacity_mw": mw,
    "issue_type": issue,
    "priority": priority,
    "crew": crew,
    "labor_hours": hours,
    "cost_usd": cost,
    "mwh_lost": mwh_lost,
})
# open tickets: anything closing after data cut-off is still open
cutoff = pd.Timestamp("2026-11-30")
df.loc[df.closed > cutoff, "closed"] = pd.NaT
df.sort_values("opened").to_csv("data/work_orders.csv", index=False)
print(df.shape, "open tickets:", df.closed.isna().sum(), "cost $M:", round(df.cost_usd.sum() / 1e6, 1))
