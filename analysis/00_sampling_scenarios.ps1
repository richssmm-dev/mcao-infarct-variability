# 00_sampling_scenarios.ps1
# Phase 0 - feasibility arithmetic for the three sampling strategies.
# Input : reports/00_record_counts_by_year.csv (query pm_C = title/abstract + MeSH species, reviews removed)
# Output: reports/00_sampling_scenarios.csv
# Yield assumptions are explicit parameters, NOT data. They are bracketed by the published
# groups-per-article ratios of Strom 2013 (502/346), Ingberg 2016 (500/334) and Usui 2021 (1318/778)
# and must be replaced by the pilot estimate before the protocol is finalised.

$root = Split-Path -Parent $PSScriptRoot
$c = Import-Csv (Join-Path $root "reports/00_record_counts_by_year.csv")
$col = "pm_C_B_minus_reviews"

# NOTE (2026-11-12): summing per-year counts double-counts records whose electronic and print
# publication dates fall in different years ([dp] matches both). Period totals are therefore taken
# from a single range query (unique records); per-year counts are kept only for allocation shares.
$j = Get-Content (Join-Path $root "data/raw/search_results/00_count_queries_2026-11-12.json") -Raw | ConvertFrom-Json
$qC = $j.queries.pubmed.pm_C_B_minus_reviews
function Sum-Years($from, $to) {
    $u = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&rettype=count&retmode=json&tool=mcao_variability_sr&term=" + [uri]::EscapeDataString("($qC) AND ${from}:${to}[dp]")
    $r = Invoke-RestMethod $u -TimeoutSec 60; Start-Sleep -Milliseconds 500; [int]$r.esearchresult.count
}

$eligibility = @(0.40, 0.55, 0.70)          # fraction of retrieved records with an extractable control group (assumption)
$groupsPerStudy = @(1.45, 1.69)             # published range (Strom 2013 = 1.45; Usui 2021 = 1.69)

$scen = [ordered]@{
    "a_census_2000_2025"          = Sum-Years 2000 2025
    "a_census_2000_2026partial"   = Sum-Years 2000 2026
    "b_window_2015_2025"          = Sum-Years 2015 2025
    "b_window_2020_2025"          = Sum-Years 2020 2025
    "c_stratified_sample_1500"    = 1500
    "c_stratified_sample_2000"    = 2000
}

$out = foreach ($k in $scen.Keys) {
    foreach ($e in $eligibility) { foreach ($g in $groupsPerStudy) {
        [pscustomobject]@{ scenario = $k; records_to_screen = $scen[$k]; assumed_eligibility = $e; assumed_groups_per_study = $g
                           expected_studies = [math]::Round($scen[$k] * $e); expected_control_groups = [math]::Round($scen[$k] * $e * $g) }
    } }
}
$out | Export-Csv (Join-Path $root "reports/00_sampling_scenarios.csv") -NoTypeInformation -Encoding UTF8
$out | Group-Object scenario | ForEach-Object {
    $min = ($_.Group | Measure-Object expected_control_groups -Minimum).Minimum
    $max = ($_.Group | Measure-Object expected_control_groups -Maximum).Maximum
    "{0,-28} records={1,5}  control groups ~ {2}-{3}" -f $_.Name, $_.Group[0].records_to_screen, $min, $max
}

# Proportional allocation with a per-year floor, for strategy (c), N = 2000, years 2000-2025
$N = 2000; $floor = 30
$yrs = $c | Where-Object { [int]$_.year -le 2025 }
$tot = ($yrs | Measure-Object -Property $col -Sum).Sum
$alloc = $yrs | ForEach-Object { [pscustomobject]@{ year = $_.year; records = [int]$_.$col; take = [math]::Max($floor, [math]::Round($N * [int]$_.$col / $tot)) } }
"Allocation (N target $N, floor $floor): actual total = $(($alloc | Measure-Object take -Sum).Sum)"
$alloc | ForEach-Object { "{0}: {1} of {2} ({3:P0})" -f $_.year, $_.take, $_.records, ($_.take / $_.records) }
