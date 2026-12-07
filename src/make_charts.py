"""Render the README charts (consulting style: action title, grey + one red accent, direct labels)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

os.makedirs("charts", exist_ok=True)
GREY, RED, INK, MUTED = "#B8BCC2", "#C8102E", "#1F2328", "#6B7280"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": MUTED,
                     "xtick.color": INK, "ytick.color": INK})
SRC = "Source: synthetic O&M work orders, 12 solar sites (1.4 GW), Jan 2024 – Nov 2026. 2026 = Jan–Nov."

def frame(ax, title, sub):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig = ax.figure
    fig.text(0.01, 0.955, title, fontsize=13.5, fontweight="bold", color=INK, va="top")
    fig.text(0.01, 0.895, sub, fontsize=10.5, color=MUTED, va="top")

def save(fig, name):
    fig.text(0.01, 0.01, SRC, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.86))
    fig.savefig(f"charts/{name}.png", dpi=200)
    plt.close(fig)

def hbar(d, label, val, fmt, red, title, sub, name, xmax=1.25):
    d = d.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    cols = [RED if x in red else GREY for x in d[label]]
    ax.barh(d[label], d[val], color=cols, height=0.6)
    for n, v in zip(d[label], d[val]):
        ax.text(v + d[val].max() * 0.01, n, fmt(v), va="center", fontsize=10, color=INK)
    ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.set_xlim(0, d[val].max() * xmax)
    frame(ax, title, sub); save(fig, name)

# 1. Cost by issue type
d = pd.read_csv("out/cost_by_issue.csv")
hbar(d, "issue_type", "pct_of_cost", lambda v: f"{v:.0f}%", {"Inverter Fault", "Transformer"},
     "Inverters and transformers drive 62% of maintenance cost",
     "Share of total O&M cost by issue type, 2024–2026 ($904M)", "01_cost_by_issue")

# 2. Inverter faults 2025 vs 2026
d = pd.read_csv("out/inverter_faults_yoy_by_site.csv").sort_values("inv_2026", ascending=False)
fig, ax = plt.subplots(figsize=(9, 5.4))
y = range(len(d))[::-1]
ax.barh([i + 0.2 for i in y], d.inv_2025, height=0.38, color=GREY, label="2025")
ax.barh([i - 0.2 for i in y], d.inv_2026, height=0.38,
        color=[RED if s in ("Lone Star", "Desert Sun") else "#7A8088" for s in d.site], label="2026 (Jan–Nov)")
for i, a, b in zip(y, d.inv_2026, d["pct_change"]):
    ax.text(a + 80, i - 0.2, f"{b:+.0f}%", va="center", fontsize=9.5, color=INK,
            fontweight="bold" if b > 50 else "normal")
ax.set_yticks(list(y)); ax.set_yticklabels(d.site); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, loc="lower right")
frame(ax, "Inverter faults jumped ~2.5x at Lone Star and Desert Sun in 2026",
      "Inverter-fault work orders by site, 2025 vs 2026; label = change")
save(fig, "02_inverter_faults")

# 3. Quarterly cost
d = pd.read_csv("out/quarterly_trend.csv")
fig, ax = plt.subplots(figsize=(9, 5))
cols = [RED if q.startswith("2026") and q != "2026-Q4" else ("#F2B8C1" if q == "2026-Q4" else GREY) for q in d.opened_qtr]
ax.bar(d.opened_qtr, d.cost_musd, color=cols, width=0.6)
for x, v in zip(d.opened_qtr, d.cost_musd):
    ax.text(x, v + 1, f"${v:.0f}M", ha="center", fontsize=9, color=INK)
ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.tick_params(axis="x", labelsize=8.5)
frame(ax, "Quarterly maintenance cost is up ~7% in 2026",
      "O&M cost per quarter, $M (2026-Q4 covers Oct–Nov only)")
save(fig, "03_quarterly_cost")

# 4. Crew speed
d = pd.read_csv("out/crew_speed.csv")
hbar(d, "crew", "avg_days_to_close", lambda v: f"{v:.1f} days", {"Apex Field Svcs"},
     "Apex Field Svcs closes tickets ~35% slower than every other crew",
     "Average days to close a work order, by crew (similar labor hours and cost per ticket)", "04_crew_speed")

# 5. Critical backlog
d = pd.read_csv("out/critical_backlog_by_site.csv")
hbar(d, "site", "avg_days_to_close", lambda v: f"{v:.1f} days", {"Prairie Wind"},
     "Prairie Wind critical tickets take ~2.8x longer to close",
     "Average days to close Critical work orders, by site", "05_critical_backlog")
print(sorted(os.listdir("charts")))
