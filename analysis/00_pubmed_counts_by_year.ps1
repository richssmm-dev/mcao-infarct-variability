# 00_pubmed_counts_by_year.ps1
# Phase 0 - record counts per publication year for the preliminary search strategy.
# Sources: NCBI E-utilities esearch (PubMed) and Europe PMC REST search. Open APIs only.
# Output: reports/00_record_counts_by_year.csv and data/raw/search_results/00_count_queries_<date>.json
# Counts change as databases are updated; run date is recorded in every row.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$runDate = (Get-Date).ToString("yyyy-MM-dd")
$years = 2000..2026

# --- Concept blocks (from the project brief, search_strategy_draft) ---------
$model_all   = '("middle cerebral artery occlusion" OR MCAO OR tMCAO OR pMCAO OR "focal cerebral ischemia" OR "focal cerebral ischaemia" OR "intraluminal filament" OR "intraluminal suture")'
$species_all = '(rat OR rats OR mouse OR mice OR rodent*)'
$outcome_all = '("infarct volume" OR "infarct size" OR "lesion volume" OR "infarct area" OR TTC OR "triphenyltetrazolium")'

function Add-Tag([string]$block, [string]$tag) {
    # Adds a field tag after every term (quoted phrase or bare word) in a simple OR block.
    $inner = $block.Trim('(', ')')
    $terms = [regex]::Matches($inner, '"[^"]+"|[^\s()]+') | ForEach-Object { $_.Value } | Where-Object { $_ -ne 'OR' }
    '(' + (($terms | ForEach-Object { "$_$tag" }) -join ' OR ') + ')'
}

$model_tiab   = Add-Tag $model_all '[tiab]'
$species_tiab = '(' + (Add-Tag $species_all '[tiab]').Trim('(', ')') + ' OR Rats[mh] OR Mice[mh] OR Rodentia[mh])'
$outcome_tiab = Add-Tag $outcome_all '[tiab]'
$notReview    = 'NOT (review[pt] OR systematic review[pt] OR meta-analysis[pt] OR comment[pt] OR editorial[pt])'

$pubmedQueries = [ordered]@{
    "pm_A_draft_allfields"     = "$model_all AND $species_all AND $outcome_all"
    "pm_B_tiab_plus_mesh_sp"   = "$model_tiab AND $species_tiab AND $outcome_tiab"
    "pm_C_B_minus_reviews"     = "$model_tiab AND $species_tiab AND $outcome_tiab $notReview"
    # Sensitivity check: drops the outcome block (infarct terms are often only in the full text)
    "pm_F_model_species_only"  = "$model_tiab AND $species_tiab $notReview"
}

# Europe PMC: TITLE_ABS restricts to title/abstract; SRC:MED = MEDLINE/PubMed-indexed records,
# the unrestricted variant also includes PPR (preprints), AGR, CBA, etc.
$epmcCore = "TITLE_ABS:$model_all AND TITLE_ABS:$species_all AND TITLE_ABS:$outcome_all"
$epmcQueries = [ordered]@{
    "epmc_D_titleabs_allsrc"   = $epmcCore
    "epmc_E_titleabs_noMED"    = "$epmcCore NOT SRC:MED"
}

function Get-PubMedCount([string]$term) {
    $u = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&rettype=count&retmode=json&tool=mcao_variability_sr&term=" + [uri]::EscapeDataString($term)
    for ($i = 0; $i -lt 4; $i++) {
        try { $r = Invoke-RestMethod $u -TimeoutSec 60; Start-Sleep -Milliseconds 400; return [int]$r.esearchresult.count }
        catch { Start-Sleep -Seconds (2 * ($i + 1)) }
    }
    throw "PubMed request failed: $term"
}

function Get-EpmcCount([string]$q) {
    $u = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=1&resultType=idlist&query=" + [uri]::EscapeDataString($q)
    for ($i = 0; $i -lt 4; $i++) {
        try { $r = Invoke-RestMethod $u -TimeoutSec 60; Start-Sleep -Milliseconds 300; return [int]$r.hitCount }
        catch { Start-Sleep -Seconds (2 * ($i + 1)) }
    }
    throw "Europe PMC request failed: $q"
}

$rows = New-Object System.Collections.Generic.List[object]
foreach ($y in $years) {
    $row = [ordered]@{ year = $y }
    foreach ($k in $pubmedQueries.Keys) { $row[$k] = Get-PubMedCount "($($pubmedQueries[$k])) AND $y[dp]" }
    foreach ($k in $epmcQueries.Keys)   { $row[$k] = Get-EpmcCount "($($epmcQueries[$k])) AND PUB_YEAR:$y" }
    $row["run_date"] = $runDate
    $rows.Add([pscustomobject]$row)
    Write-Host ("{0}: {1}" -f $y, (($row.GetEnumerator() | Where-Object { $_.Key -notin 'year','run_date' } | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join '  '))
}

# Totals without year restriction (sanity check against the sum of years)
$totals = [ordered]@{}
foreach ($k in $pubmedQueries.Keys) { $totals[$k] = Get-PubMedCount $pubmedQueries[$k] }
foreach ($k in $epmcQueries.Keys)   { $totals[$k] = Get-EpmcCount $epmcQueries[$k] }

$outCsv = Join-Path $root "reports/00_record_counts_by_year.csv"
$rows | Export-Csv -Path $outCsv -NoTypeInformation -Encoding UTF8

$log = [ordered]@{
    run_date = $runDate
    sources  = @("NCBI E-utilities esearch (db=pubmed, rettype=count)", "Europe PMC REST search (hitCount)")
    year_restriction = "PubMed: <year>[dp]; Europe PMC: PUB_YEAR:<year>"
    queries  = [ordered]@{ pubmed = $pubmedQueries; europepmc = $epmcQueries }
    totals_all_years = $totals
}
$log | ConvertTo-Json -Depth 6 | Out-File (Join-Path $root "data/raw/search_results/00_count_queries_$runDate.json") -Encoding utf8
Write-Host "Totals:"; $totals | Format-Table
