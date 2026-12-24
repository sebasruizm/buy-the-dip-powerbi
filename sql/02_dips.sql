-- One row per dip. A dip starts when a stock first closes 10% or more below
-- its previous high, and ends when it closes at a new high (or at that high).
CREATE OR REPLACE TABLE fact_dip AS
WITH marked AS (
    SELECT *, sum(CASE WHEN close >= peak THEN 1 ELSE 0 END)
              OVER (PARTITION BY ticker ORDER BY date) AS peak_id
    FROM fact_price
),
spells AS (
    SELECT ticker, peak_id,
           min(date) AS peak_date,
           min(date) FILTER (WHERE drawdown <= -0.10) AS dip_start,
           arg_min(date, close) AS low_date,
           min(drawdown) AS depth
    FROM marked GROUP BY ticker, peak_id
),
with_recovery AS (
    SELECT *, lead(peak_date) OVER (PARTITION BY ticker ORDER BY peak_id) AS recovered_date
    FROM spells
)
SELECT ticker, peak_date, dip_start, low_date, recovered_date, depth,
       CASE WHEN depth <= -0.20 THEN '20% or more' ELSE '10% to 20%' END AS dip_size,
       recovered_date - dip_start AS days_to_recover
FROM with_recovery
WHERE dip_start IS NOT NULL;
