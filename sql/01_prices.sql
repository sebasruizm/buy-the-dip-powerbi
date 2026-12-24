-- Star schema: two dimensions and the daily price fact.
CREATE OR REPLACE TABLE dim_company AS
SELECT ticker, company, sector FROM raw_companies;

CREATE OR REPLACE TABLE dim_date AS
SELECT d::DATE AS date, year(d) AS year, month(d) AS month_number,
       strftime(d, '%b') AS month, date_trunc('month', d)::DATE AS month_start
FROM generate_series((SELECT date_trunc('year', min(date::DATE)) FROM raw_prices)::TIMESTAMP,
                     (SELECT max(date::DATE) FROM raw_prices)::TIMESTAMP,
                     INTERVAL 1 DAY) AS s(d);

-- Drawdown = how far today's close sits below the highest close so far.
CREATE OR REPLACE TABLE fact_price AS
WITH peaks AS (
    SELECT date::DATE AS date, ticker, close,
           max(close) OVER (PARTITION BY ticker ORDER BY date::DATE) AS peak
    FROM raw_prices
)
SELECT date, ticker, close, peak, close / peak - 1 AS drawdown FROM peaks;
