-- Star schema: three dimensions and the daily price fact.
CREATE OR REPLACE TABLE dim_company AS
SELECT ticker, company, sector,
       CASE WHEN sector = 'Benchmark' THEN 'Benchmark' ELSE 'Stock' END AS kind
FROM raw_companies;

CREATE OR REPLACE TABLE dim_strategy AS
SELECT * FROM (VALUES ('Monthly', 1), ('Buy 10% dips', 2), ('Buy 20% dips', 3)) AS t(strategy, sort_order);

CREATE OR REPLACE TABLE dim_date AS
SELECT d::DATE AS date, year(d) AS year, month(d) AS month_number,
       strftime(d, '%b') AS month, date_trunc('month', d)::DATE AS month_start
FROM generate_series((SELECT date_trunc('year', min(date::DATE)) FROM raw_prices)::TIMESTAMP,
                     (SELECT max(date::DATE) FROM raw_prices)::TIMESTAMP,
                     INTERVAL 1 DAY) AS s(d);

-- Drawdown = how far today's close sits below the highest close so far.
CREATE OR REPLACE TABLE fact_price AS
WITH complete_days AS (   -- skip days when any stock has no price, so totals always cover all of them
    SELECT date FROM raw_prices GROUP BY date
    HAVING count(DISTINCT ticker) = (SELECT count(DISTINCT ticker) FROM raw_prices)
),
peaks AS (
    SELECT date::DATE AS date, ticker, close,
           max(close) OVER (PARTITION BY ticker ORDER BY date::DATE) AS peak
    FROM raw_prices JOIN complete_days USING (date)
)
SELECT date, ticker, close, peak, close / peak - 1 AS drawdown FROM peaks;
