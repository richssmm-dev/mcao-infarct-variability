# 13_draw_sample.R
# Phase 2/3 - stratified random sample of N = 2,000 records from the sampling universe (protocol item 8).
# Strata: publication year (2000-2025). Proportional allocation with a floor of 30 per year; largest-remainder
# rounding so the total is exactly N. Fixed seed.
# Input : data/processed/records_deduplicated.csv (12_deduplicate.R; column sampling_universe)
# Output: data/processed/sample_2000.csv, reports/02_sample_allocation.csv
# Usage : Rscript analysis/13_draw_sample.R            (draws and writes)
#         Rscript analysis/13_draw_sample.R --dry-run  (prints the allocation only)

suppressPackageStartupMessages({ library(dplyr); library(readr) })
N <- 2000; FLOOR <- 30; SEED <- 20261120
dry <- "--dry-run" %in% commandArgs(trailingOnly = TRUE)

u <- read_csv("data/processed/records_deduplicated.csv", show_col_types = FALSE, guess_max = 50000) |>
  filter(sampling_universe)
pop <- u |> count(year, name = "universe")

alloc <- pop |> mutate(raw = N * universe / sum(universe), take = pmax(FLOOR, floor(raw)))
# largest-remainder adjustment to hit N exactly (never below the floor, never above the stratum size)
diff <- N - sum(alloc$take)
ord <- order(alloc$raw - floor(alloc$raw), decreasing = diff > 0)
i <- 1
while (diff != 0) {
  k <- ord[(i - 1) %% nrow(alloc) + 1]
  if (diff > 0 && alloc$take[k] < alloc$universe[k]) { alloc$take[k] <- alloc$take[k] + 1; diff <- diff - 1 }
  if (diff < 0 && alloc$take[k] > FLOOR) { alloc$take[k] <- alloc$take[k] - 1; diff <- diff + 1 }
  i <- i + 1
}
alloc <- alloc |> mutate(fraction = round(take / universe, 3)) |> select(year, universe, take, fraction)
print(as.data.frame(alloc)); cat("Total universe:", sum(alloc$universe), " sample:", sum(alloc$take), "\n")
if (dry) quit(save = "no")

set.seed(SEED)
smp <- u |> arrange(record_id) |> group_by(year) |>
  group_modify(function(d, k) d[sample.int(nrow(d), alloc$take[alloc$year == k$year]), ]) |>
  ungroup() |> arrange(year, record_id) |>
  mutate(sample_id = sprintf("S%04d", row_number()), seed = SEED, drawn_on = format(Sys.Date()))
stopifnot(nrow(smp) == N, !anyDuplicated(smp$record_id))
write_csv(smp |> select(sample_id, record_id, everything()), "data/processed/sample_2000.csv")
write_csv(alloc, "reports/02_sample_allocation.csv")
cat("Sample written: data/processed/sample_2000.csv\n")
