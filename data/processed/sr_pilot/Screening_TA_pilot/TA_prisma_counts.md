# PRISMA 2020 counts - title/abstract stage

```mermaid
flowchart TD
  I["Records identified from databases (n = 250)<br/>PubMed n = 250"]
  R["Records removed before screening:<br/>duplicate records (n = 0)"]
  S["Records screened (n = 250)"]
  X["Records excluded (n = 5)<br/>E1 Publication type (review, meta-analysis, editorial, comment, letter, erratum, protocol, conference abstract, book chapter): 1<br/>E3 Model not MCAO focal ischaemia (global, photothrombotic, endothelin-1, neonatal hypoxia-ischaemia, haemorrhage, TBI, other organ): 4"]
  F["Reports sought for retrieval (n = 245)"]
  I --> R
  I --> S
  S --> X
  S --> F
```

```json
{
 "stage": "ta",
 "tool": "sr-screener 1.0.0",
 "complete": true,
 "pending_records": 0,
 "state_problems": [],
 "identified_by_database": {
  "PubMed": 250
 },
 "identified_total": 250,
 "duplicates_removed": 0,
 "records_screened": 250,
 "records_to_screen": 250,
 "records_excluded": 5,
 "excluded_by_code": {
  "E1": 1,
  "E3": 4
 },
 "reports_sought_for_retrieval": 245,
 "advanced_include": 239,
 "advanced_unclear": 6,
 "advanced_outside_allowed_languages": 13,
 "agreement": {
  "n": 250,
  "both_advance": 245,
  "both_exclude": 5,
  "a_only_advance": 0,
  "b_only_advance": 0,
  "observed_agreement": 1.0,
  "kappa": 1.0,
  "pabak": 1.0,
  "conflicts": 0,
  "resolved_by": {
   "A+B": 250
  }
 },
 "decided_by": {
  "A+B": 250
 }
}
```
