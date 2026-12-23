SELECT
    poll_type,
    ROUND(100.0 * AVG(leave), 2) AS avg_leave_pct,
    ROUND(100.0 * AVG(remain), 2) AS avg_remain_pct,
    ROUND(100.0 * AVG(undecided), 2) AS avg_undecided_pct,
    COUNT(*) AS poll_count,
    ROUND(100.0 * (AVG(leave) + AVG(remain) + AVG(undecided)), 6) AS component_sum_pct,
    ROUND(100.0 * (AVG(leave) + AVG(remain) + AVG(undecided)) - 100, 6) AS gap_from_100_pp
FROM read_csv_auto('data/brexit.csv', header = true)
GROUP BY poll_type
ORDER BY poll_type;
