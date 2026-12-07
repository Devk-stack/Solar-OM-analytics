-- name: kpis
SELECT count(*)                                   AS work_orders,
       round(sum(cost_usd) / 1e6, 1)              AS cost_musd,
       round(sum(mwh_lost))                       AS mwh_lost,
       round(sum(revenue_lost_usd) / 1e6, 1)      AS revenue_lost_musd,
       round(avg(days_to_close), 2)               AS avg_days_to_close,
       sum(is_open::int)                          AS open_tickets
FROM v_wo;

-- name: cost_by_year
SELECT opened_year, count(*) AS work_orders, round(sum(cost_usd)/1e6,1) AS cost_musd,
       round(sum(revenue_lost_usd)/1e6,1) AS revenue_lost_musd
FROM v_wo GROUP BY 1 ORDER BY 1;

-- name: cost_by_site
SELECT site, state, capacity_mw, count(*) AS work_orders,
       round(sum(cost_usd)/1e6,1) AS cost_musd,
       round(sum(cost_usd)/capacity_mw/1e3,1) AS cost_k_per_mw,
       round(100*sum(cost_usd)/sum(sum(cost_usd)) OVER (),1) AS pct_of_cost
FROM v_wo GROUP BY site, state, capacity_mw ORDER BY cost_musd DESC;

-- name: cost_by_issue
SELECT issue_type, count(*) AS work_orders,
       round(100.0*count(*)/sum(count(*)) OVER (),1) AS pct_of_tickets,
       round(sum(cost_usd)/1e6,1) AS cost_musd,
       round(100*sum(cost_usd)/sum(sum(cost_usd)) OVER (),1) AS pct_of_cost,
       round(sum(revenue_lost_usd)/1e6,1) AS revenue_lost_musd
FROM v_wo GROUP BY 1 ORDER BY cost_musd DESC;

-- name: quarterly_trend
SELECT opened_qtr, count(*) AS work_orders, round(sum(cost_usd)/1e6,1) AS cost_musd,
       round(sum(revenue_lost_usd)/1e6,1) AS revenue_lost_musd
FROM v_wo GROUP BY 1 ORDER BY 1;

-- name: inverter_faults_yoy_by_site
SELECT site,
       count(*) FILTER (WHERE opened_year = 2025 AND issue_type = 'Inverter Fault') AS inv_2025,
       count(*) FILTER (WHERE opened_year = 2026 AND issue_type = 'Inverter Fault') AS inv_2026,
       round(100.0 * (count(*) FILTER (WHERE opened_year = 2026 AND issue_type = 'Inverter Fault')
             / nullif(count(*) FILTER (WHERE opened_year = 2025 AND issue_type = 'Inverter Fault'),0) - 1)) AS pct_change
FROM v_wo WHERE opened < DATE '2026-12-01'
GROUP BY 1 ORDER BY pct_change DESC;

-- name: crew_speed
SELECT crew, count(*) AS work_orders,
       round(avg(days_to_close),2) AS avg_days_to_close,
       round(avg(labor_hours),2)   AS avg_labor_hours,
       round(avg(cost_usd))        AS avg_cost
FROM v_wo GROUP BY 1 ORDER BY avg_days_to_close DESC;

-- name: critical_backlog_by_site
SELECT site, count(*) AS critical_tickets, round(avg(days_to_close),2) AS avg_days_to_close,
       sum(is_open::int) AS still_open
FROM v_wo WHERE priority = 'Critical' GROUP BY 1 ORDER BY avg_days_to_close DESC;

-- name: site_issue_matrix
SELECT site, issue_type, round(sum(cost_usd)/1e6,2) AS cost_musd
FROM v_wo GROUP BY 1,2 ORDER BY 1,2;

-- name: priority_by_issue
SELECT issue_type, priority, count(*) AS tickets, round(sum(cost_usd)/1e6,2) AS cost_musd
FROM v_wo GROUP BY 1,2 ORDER BY 1,2;
