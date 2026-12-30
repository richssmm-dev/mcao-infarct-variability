# 00_prior_reviews_search.ps1
# Phase 0 - find published systematic reviews / meta-analyses / meta-research on infarct
# volume variability, sample size, mortality or attrition in rodent focal ischaemia models.
# Sources: PubMed (E-utilities esearch + esummary) and Europe PMC REST. Open APIs only.
# Output: data/raw/search_results/00_prior_reviews_<source>_<date>.csv (one row per record and query)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$runDate = (Get-Date).ToString("yyyy-MM-dd")

$model = '("middle cerebral artery occlusion"[tiab] OR MCAO[tiab] OR "focal cerebral ischemia"[tiab] OR "focal cerebral ischaemia"[tiab] OR "experimental stroke"[tiab] OR "animal models of stroke"[tiab] OR "rodent stroke"[tiab] OR "stroke models"[tiab] OR "Infarction, Middle Cerebral Artery"[mh])'
$pmQueries = [ordered]@{
    "Q1_var_metaanalysis" = "$model AND (variability[tiab] OR variance[tiab] OR `"coefficient of variation`"[tiab] OR heterogeneity[tiab] OR reproducibility[tiab]) AND (meta-analysis[tiab] OR meta-analysis[pt] OR `"systematic review`"[tiab] OR systematic review[pt] OR meta-research[tiab] OR `"meta-epidemiolog*`"[tiab])"
    "Q2_mortality_meta"   = "$model AND (mortality[tiab] OR attrition[tiab] OR exclusion*[tiab] OR `"animal loss`"[tiab]) AND (meta-analysis[tiab] OR meta-analysis[pt] OR `"systematic review`"[tiab] OR systematic review[pt] OR meta-research[tiab])"
    "Q3_sample_size"      = "$model AND (`"sample size`"[tiab] OR `"power calculation`"[tiab] OR `"power analysis`"[tiab] OR `"statistical power`"[tiab] OR underpowered[tiab])"
    "Q4_camarades"        = "(CAMARADES[tiab] OR Macleod MR[au] OR Sena ES[au] OR Sena E[au] OR Howells DW[au]) AND (stroke[tiab] OR ischemi*[tiab] OR ischaemi*[tiab]) AND (meta-analysis[tiab] OR meta-analysis[pt] OR `"systematic review`"[tiab] OR systematic review[pt] OR variab*[tiab])"
    "Q5_multicentre"      = "(multicenter[tiab] OR multicentre[tiab] OR multi-center[tiab] OR multi-centre[tiab] OR `"preclinical randomized controlled`"[tiab] OR MultiPART[tiab] OR SPAN[tiab] OR `"Stroke Preclinical Assessment Network`"[tiab]) AND $model AND (preclinical[tiab] OR mice[tiab] OR rats[tiab] OR mouse[tiab] OR rat[tiab])"
    "Q6_infarct_var_method" = "$model AND (`"infarct volume`"[tiab] OR `"infarct size`"[tiab] OR `"lesion volume`"[tiab]) AND (variability[tiab] OR `"coefficient of variation`"[tiab] OR variance[tiab]) AND (rat*[tiab] OR mouse[tiab] OR mice[tiab])"
}

function Invoke-Json([string]$u) {
    for ($i = 0; $i -lt 4; $i++) {
        try { $r = Invoke-RestMethod $u -TimeoutSec 90; Start-Sleep -Milliseconds 400; return $r }
        catch { Start-Sleep -Seconds (2 * ($i + 1)) }
    }
    throw "Request failed: $u"
}

$pmRows = New-Object System.Collections.Generic.List[object]
foreach ($k in $pmQueries.Keys) {
    $q = $pmQueries[$k]
    $es = Invoke-Json ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=500&tool=mcao_variability_sr&term=" + [uri]::EscapeDataString($q))
    $ids = @($es.esearchresult.idlist)
    Write-Host "$k : $($es.esearchresult.count) hits"
    for ($s = 0; $s -lt $ids.Count; $s += 150) {
        $chunk = $ids[$s..([math]::Min($s + 149, $ids.Count - 1))] -join ','
        $sum = Invoke-Json "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&tool=mcao_variability_sr&id=$chunk"
        foreach ($id in $sum.result.uids) {
            $d = $sum.result.$id
            $doi = ($d.articleids | Where-Object { $_.idtype -eq 'doi' } | Select-Object -First 1).value
            $pmRows.Add([pscustomobject]@{
                query_id = $k; pmid = $id; doi = $doi; year = ($d.pubdate -split ' ')[0]
                first_author = ($d.authors | Select-Object -First 1).name; journal = $d.source
                pubtype = ($d.pubtype -join '; '); title = $d.title; run_date = $runDate
            })
        }
    }
}
$pmRows | Export-Csv (Join-Path $root "data/raw/search_results/00_prior_reviews_pubmed_$runDate.csv") -NoTypeInformation -Encoding UTF8
($pmQueries | ConvertTo-Json) | Out-File (Join-Path $root "data/raw/search_results/00_prior_reviews_queries_$runDate.json") -Encoding utf8

# Europe PMC: catches preprints and non-MEDLINE records
$epmcQ = '(TITLE_ABS:("middle cerebral artery occlusion" OR MCAO OR "focal cerebral ischemia" OR "experimental stroke") AND TITLE_ABS:("infarct volume" OR "infarct size" OR mortality OR "sample size") AND TITLE_ABS:(variability OR "coefficient of variation" OR "meta-analysis" OR "systematic review" OR "meta-research"))'
$epRows = New-Object System.Collections.Generic.List[object]
$cursor = '*'
do {
    $r = Invoke-Json ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=500&resultType=lite&cursorMark=" + [uri]::EscapeDataString($cursor) + "&query=" + [uri]::EscapeDataString($epmcQ))
    foreach ($x in $r.resultList.result) {
        $epRows.Add([pscustomobject]@{ source = $x.source; id = $x.id; pmid = $x.pmid; doi = $x.doi; year = $x.pubYear; first_author = ($x.authorString -split ',')[0]; journal = $x.journalTitle; pubtype = $x.pubType; title = $x.title; run_date = $runDate })
    }
    $next = $r.nextCursorMark
    if ($next -eq $cursor) { break }; $cursor = $next
} while ($r.resultList.result.Count -gt 0)
Write-Host "Europe PMC: $($r.hitCount) hits"
$epRows | Export-Csv (Join-Path $root "data/raw/search_results/00_prior_reviews_europepmc_$runDate.csv") -NoTypeInformation -Encoding UTF8
$epmcQ | Out-File (Join-Path $root "data/raw/search_results/00_prior_reviews_europepmc_query_$runDate.txt") -Encoding utf8
