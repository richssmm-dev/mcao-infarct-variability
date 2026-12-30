# Infarct volume variability in rodent MCAO models

Data, code and calculator for a systematic review and meta-analysis of **variability in ischemic
control groups** of the rodent middle cerebral artery occlusion model. Ischemic control means the
occluded, untreated arm that a treatment study compares against, never a sham-operated group. The
review asks how much that group's infarct volume varies, because that number, and not the size of
the infarct, is what a sample size calculation needs.

Principal investigator: Richard Simon Machado, Universidade do Estado de Santa Catarina, Departamento
de Ciências Biológicas.

## What the review found

The pooled coefficient of variation across 611 control groups from 375 studies is **0.217**
(95% CI 0.202 to 0.234). The 95% prediction interval runs from **0.056 to 0.839**, so a laboratory
planning a new experiment cannot assume the pooled value applies to it. Most of the heterogeneity sits
between studies rather than between groups inside a study, which means copying a published protocol
does not buy the reproducibility of the laboratory that published it.

Five independent analyses point the same way: the better conducted the study, the more variability it
reports. The pooled estimate is therefore a floor.

## The calculator

`calculator/index.html` turns these estimates into animals per group. Two files, 46 KB, no
dependencies and no network calls, so it runs from a web address, from a downloaded folder, or from
this archive years from now. It answers with a range rather than a single number, because the
prediction interval is what the evidence supports.

## What is here, and what is not

| Folder | Content |
|---|---|
| `analysis/` | Every script, numbered in execution order: 33 R, 62 Python, 3 PowerShell |
| `data/raw/` | Search results as retrieved, each with its query string and date |
| `data/processed/` | Screening, extraction and analysis datasets, including every result table the paper cites |
| `protocol/` | The protocol and its sixteen amendments, each dated and with its reason |
| `reports/` | The phase reports, including the pre-manuscript audit and the pipeline audit |
| `manuscript/` | Manuscript sections |
| `figures/` | Every figure, PNG and PDF |
| `calculator/` | The sample size calculator |

Two things are deliberately absent. **Full-text PDFs** are not redistributable, so they are not here.
**Abstract text** has been emptied from the 22 files that carried it, because the copyright belongs to
the publishers; see `MANIFEST.md` for the file list and the counts. Every identifier survives, so the
abstracts can be fetched again from the source and the screening reproduced in full.

## Reproducing the analysis

R 4.6.2 with a project-local library managed by `renv`:

```
Rscript -e "renv::restore()"
```

The scripts run in numeric order and each one names its inputs and outputs in its header. There is no
master script: the pipeline was run in phases with the PI approving each, and the numbering records
that order. The analysis proper starts at `50_build_analysis_dataset.R`, which assembles the dataset
every later script reads.

Several scripts fit multilevel models over hundreds of groups and take minutes rather than seconds.

## A note on reading the result tables

Every table carries both scenarios. `as_reported` takes each paper's dispersion label at face value;
`sem_assumed` re-reads SD-labelled groups with a coefficient of variation below 0.10 as standard
errors, because ambiguous labelling is this review's largest single source of uncertainty. Neither is
the "true" answer, and the paper reports both throughout.

## Licence

Code is MIT (`LICENSE`). Data, tables and figures are CC BY 4.0 (`LICENSE-DATA`). Bibliographic
records assembled from PubMed, Europe PMC, Embase, Scopus and Web of Science remain subject to those
sources' own terms.

## Citation

The manuscript is in preparation. Until it appears, cite this archive:

> Machado RS. Infarct volume variability in ischemic control groups of rodent MCAO models: data,
> code and calculator.
> Zenodo. https://doi.org/10.5281/zenodo.25772088

That is the concept DOI and it always resolves to the newest version. Version v1.0.0 has its own
DOI, 10.5281/zenodo.25772089, for citing this exact state.
