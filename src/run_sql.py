"""Run every named query in sql/analysis.sql, save CSVs + one JSON, and build pivot workbook."""
import json, re
import duckdb, pandas as pd

con = duckdb.connect("data/ops.duckdb", read_only=True)
text = open("sql/analysis.sql").read()
queries = dict(re.findall(r"-- name: (\w+)\n(.*?);", text, flags=re.S))

results = {}
for name, q in queries.items():
    df = con.execute(q).df()
    df.to_csv(f"out/{name}.csv", index=False)
    results[name] = json.loads(df.to_json(orient="records", date_format="iso"))
    print(f"{name:32s} {len(df):3d} rows")
json.dump(results, open("out/results.json", "w"), indent=1)

# pivots with pandas (same as spreadsheet pivots, but on 500k rows)
wo = con.execute("SELECT * FROM v_wo").df()
with pd.ExcelWriter("out/pivots.xlsx") as xw:
    wo.pivot_table(index="site", columns="issue_type", values="cost_usd", aggfunc="sum", margins=True).round(0).to_excel(xw, "Cost site x issue")
    wo.pivot_table(index="issue_type", columns="priority", values="work_order", aggfunc="count", margins=True).to_excel(xw, "Tickets issue x priority")
    wo.pivot_table(index="opened_qtr", columns="issue_type", values="cost_usd", aggfunc="sum", margins=True).round(0).to_excel(xw, "Cost qtr x issue")
    wo.pivot_table(index="crew", columns="priority", values="days_to_close", aggfunc="mean").round(2).to_excel(xw, "Days to close crew x prio")
