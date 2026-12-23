.libPaths(c(path.expand("~/R/library"), .libPaths()))
library(dplyr)

polls <- read.csv("data/brexit.csv")

result <- polls %>%
  group_by(poll_type) %>%
  summarise(
    avg_leave_pct = round(mean(leave, na.rm = TRUE) * 100, 2),
    avg_remain_pct = round(mean(remain, na.rm = TRUE) * 100, 2),
    avg_undecided_pct = round(mean(undecided, na.rm = TRUE) * 100, 2),
    poll_count = n(),
    component_sum_pct = 100 * (
      mean(leave, na.rm = TRUE) +
        mean(remain, na.rm = TRUE) +
        mean(undecided, na.rm = TRUE)
    ),
    .groups = "drop"
  ) %>%
  mutate(gap_from_100_pp = component_sum_pct - 100)

print(as.data.frame(result), digits = 8, row.names = FALSE)
