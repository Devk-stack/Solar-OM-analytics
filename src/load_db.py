"""Load the CSV into a DuckDB database and add a clean analytics view."""
import duckdb

con = duckdb.connect("data/ops.duckdb")
con.execute("DROP TABLE IF EXISTS work_orders")
con.execute("""
CREATE TABLE work_orders AS
SELECT * FROM read_csv_auto('data/work_orders.csv', header=true, dateformat='%Y-%m-%d')
""")
con.execute("DROP VIEW IF EXISTS v_wo")
con.execute("""
CREATE VIEW v_wo AS
SELECT *,
       date_trunc('month', opened)                         AS opened_month,
       year(opened)                                        AS opened_year,
       year(opened) || '-Q' || quarter(opened)             AS opened_qtr,
       date_diff('day', opened, closed)                    AS days_to_close,
       closed IS NULL                                      AS is_open,
       mwh_lost * 45.0                                     AS revenue_lost_usd   -- $45/MWh PPA assumption
FROM work_orders
""")
print(con.execute("SELECT count(*), min(opened), max(opened) FROM work_orders").fetchall())
