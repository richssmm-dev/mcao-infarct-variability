# setup_environment.R
# One-off: creates the project-local R library with renv and records it in renv.lock.
# Re-create on another machine with: Rscript -e "renv::restore()"

options(repos = c(CRAN = "https://cloud.r-project.org"))
if (!requireNamespace("renv", quietly = TRUE)) install.packages("renv")

renv::init(bare = TRUE, restart = FALSE)
renv::settings$snapshot.type("all")

pkgs <- c(
  "metafor",     # multilevel meta-analysis (MN, SDLN, CVLN, proportions)
  "estmeansd",   # median/IQR -> mean/SD (Wan, Luo, McGrath methods)
  "pwr",         # sample size tables
  "readr", "dplyr", "tidyr", "stringr", "purrr",
  "jsonlite", "httr2", "xml2",   # API access (PubMed, Europe PMC, Crossref, Unpaywall)
  "irr",         # Cohen's kappa for screening / extraction QC
  "ggplot2", "patchwork"
)
renv::install(pkgs)
renv::snapshot(prompt = FALSE)
cat("R", R.version.string, "\n")
