-- Row-level audit of the reported shares. CSV share fields are fractions, so 1.0 = 100%.
WITH polls AS (
    SELECT
        column0 AS poll_id,
        startdate,
        enddate,
        pollster,
        poll_type,
        samplesize,
        remain,
        leave,
        undecided,
        remain + leave + undecided AS share_sum,
        remain + leave + undecided - 1.0 AS diff_from_1
    FROM read_csv_auto('data/brexit.csv', header = true)
)
SELECT
    COUNT(*) AS row_count,
    COUNT(*) FILTER (WHERE remain IS NULL) AS missing_remain,
    COUNT(*) FILTER (WHERE leave IS NULL) AS missing_leave,
    COUNT(*) FILTER (WHERE undecided IS NULL) AS missing_undecided,
    COUNT(*) FILTER (WHERE share_sum IS NULL) AS missing_share_sum,
    MIN(share_sum) AS min_share_sum,
    MAX(share_sum) AS max_share_sum,
    MIN(diff_from_1) AS min_diff_from_1,
    MAX(diff_from_1) AS max_diff_from_1,
    COUNT(*) FILTER (WHERE ABS(diff_from_1) < 0.000001) AS rows_summing_to_1_within_1e_6,
    COUNT(*) FILTER (WHERE ABS(diff_from_1) >= 0.000001) AS rows_not_summing_to_1
FROM polls;

WITH polls AS (
    SELECT
        column0 AS poll_id,
        startdate,
        enddate,
        pollster,
        poll_type,
        samplesize,
        remain,
        leave,
        undecided,
        remain + leave + undecided AS share_sum,
        remain + leave + undecided - 1.0 AS diff_from_1
    FROM read_csv_auto('data/brexit.csv', header = true)
)
SELECT
    poll_id,
    startdate,
    enddate,
    pollster,
    poll_type,
    samplesize,
    leave,
    remain,
    undecided,
    ROUND(100 * share_sum, 4) AS share_sum_pct,
    ROUND(100 * diff_from_1, 4) AS diff_from_100_pp
FROM polls
ORDER BY ABS(diff_from_1) DESC, poll_id
LIMIT 12;

WITH polls AS (
    SELECT ROUND(100 * (remain + leave + undecided)) AS share_sum_pct
    FROM read_csv_auto('data/brexit.csv', header = true)
)
SELECT share_sum_pct, COUNT(*) AS row_count
FROM polls
GROUP BY share_sum_pct
ORDER BY share_sum_pct;
