-- =============================================================
-- Reporting queries on the ParaBank test results database
-- =============================================================
USE parabank_qa;

-- 1. Pass rate of every run (latest first)
SELECT run_id, started_at, browser, total, passed, failed, skipped,
       ROUND(100 * passed / NULLIF(total - skipped, 0), 1) AS pass_rate_pct
FROM test_runs
ORDER BY run_id DESC;

-- 2. Pass / fail summary per suite for the latest run
SELECT suite,
       COUNT(*)                         AS total,
       SUM(outcome = 'passed')          AS passed,
       SUM(outcome = 'failed')          AS failed,
       ROUND(AVG(duration_sec), 2)      AS avg_seconds
FROM test_results
WHERE run_id = (SELECT MAX(run_id) FROM test_runs)
GROUP BY suite
ORDER BY suite;

-- 3. Failed tests in the latest run with their error
SELECT test_name, suite, LEFT(error_message, 150) AS error
FROM test_results
WHERE outcome = 'failed'
  AND run_id = (SELECT MAX(run_id) FROM test_runs);

-- 4. Flaky tests: passed in some runs and failed in others
SELECT test_name,
       SUM(outcome = 'passed') AS times_passed,
       SUM(outcome = 'failed') AS times_failed
FROM test_results
GROUP BY test_name
HAVING times_passed > 0 AND times_failed > 0
ORDER BY times_failed DESC;

-- 5. Ten slowest tests on average
SELECT test_name, suite, ROUND(AVG(duration_sec), 2) AS avg_seconds, COUNT(*) AS runs
FROM test_results
WHERE outcome <> 'skipped'
GROUP BY test_name, suite
ORDER BY avg_seconds DESC
LIMIT 10;

-- 6. Balance mismatches: same account and run, UI and API disagree (self-join)
SELECT ui.run_id, ui.account_id, ui.balance AS ui_balance, api.balance AS api_balance,
       ui.balance - api.balance AS difference
FROM balance_snapshots ui
JOIN balance_snapshots api
  ON api.account_id = ui.account_id
 AND api.run_id = ui.run_id
 AND api.source = 'API'
WHERE ui.source = 'UI'
  AND ui.balance <> api.balance;
