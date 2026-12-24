-- Every strategy receives $500 on the first trading day of each month.
--   Monthly:       buys that day.
--   Buy 10%/20%:   holds cash. When a close is 10%/20% below the high, it puts
--                  all its cash in at the NEXT day's close (no peeking ahead).
CREATE OR REPLACE TABLE fact_strategy AS
WITH days AS (
    SELECT date, ticker, close,
           lag(drawdown) OVER w AS prior_drawdown,
           CASE WHEN row_number() OVER (PARTITION BY ticker, date_trunc('month', date) ORDER BY date) = 1
                THEN 500.0 ELSE 0 END AS deposit
    FROM fact_price WINDOW w AS (PARTITION BY ticker ORDER BY date)
),
rules(strategy, trigger) AS (
    VALUES ('Monthly', NULL), ('Buy 10% dips', -0.10), ('Buy 20% dips', -0.20)
),
running AS (
    SELECT r.strategy, d.*,
           sum(deposit) OVER (PARTITION BY r.strategy, ticker ORDER BY date) AS deposited,
           CASE WHEN r.trigger IS NULL THEN deposit > 0
                ELSE coalesce(prior_drawdown <= r.trigger, false) END AS buys
    FROM days d CROSS JOIN rules r
),
-- Each purchase spends everything deposited since the previous purchase.
spent AS (
    SELECT *, coalesce(max(CASE WHEN buys THEN deposited END)
                       OVER (PARTITION BY strategy, ticker ORDER BY date), 0) AS total_spent
    FROM running
),
purchases AS (
    SELECT *, total_spent - coalesce(lag(total_spent)
                       OVER (PARTITION BY strategy, ticker ORDER BY date), 0) AS amount
    FROM spent
),
holdings AS (
    SELECT *, sum(amount / close) OVER (PARTITION BY strategy, ticker ORDER BY date) AS shares
    FROM purchases
)
SELECT date, ticker, strategy, deposited,
       deposited - total_spent AS cash,
       shares * close + deposited - total_spent AS value
FROM holdings
QUALIFY row_number() OVER (PARTITION BY strategy, ticker, date_trunc('month', date)
                           ORDER BY date DESC) = 1;   -- month-end snapshots
