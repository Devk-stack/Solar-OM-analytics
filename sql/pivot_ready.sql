-- Pivot-ready table: one row per month x site x issue x priority x crew.
-- Sum columns pivot with SUM; average = sum / count (use a calculated field).
SELECT strftime(opened_month, '%Y-%m')        AS month,
       opened_year                            AS year,
       opened_qtr                             AS quarter,
       site, state, capacity_mw, issue_type, priority, crew,
       count(*)                               AS tickets,
       sum(is_open::int)                      AS open_tickets,
       count(closed)                          AS closed_tickets,
       round(sum(cost_usd))                   AS cost_usd,
       round(sum(labor_hours),1)              AS labor_hours,
       round(sum(mwh_lost),2)                 AS mwh_lost,
       round(sum(revenue_lost_usd))           AS revenue_lost_usd,
       coalesce(sum(days_to_close),0)         AS days_to_close_total
FROM v_wo
GROUP BY ALL
ORDER BY 1, site, issue_type, priority, crew
