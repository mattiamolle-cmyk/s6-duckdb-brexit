-- Sample-size-weighted poll estimate for the final 30 days before the referendum.
-- Excludes undecided respondents by normalizing Leave and Remain to their combined share.
WITH polls AS (
    SELECT
        samplesize,
        remain,
        leave
    FROM read_csv_auto('data/brexit.csv', header = true)
    WHERE enddate >= DATE '2016-05-24'
      AND enddate <= DATE '2016-06-23'
      AND samplesize > 0
), totals AS (
    SELECT
        SUM(samplesize * leave) AS leave_weight,
        SUM(samplesize * remain) AS remain_weight
    FROM polls
)
SELECT
    ROUND(100.0 * leave_weight / NULLIF(leave_weight + remain_weight, 0), 2) AS leave_pct,
    ROUND(100.0 * remain_weight / NULLIF(leave_weight + remain_weight, 0), 2) AS remain_pct
FROM totals;
