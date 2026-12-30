# PRISMA 2020 counts - title/abstract stage

```mermaid
flowchart TD
  I["Records identified from databases (n = 2000)<br/>Sample (5 databases) n = 2000"]
  R["Records removed before screening:<br/>duplicate records (n = 0)"]
  S["Records screened (n = 2000)"]
  X["Records excluded (n = 131)<br/>E1 Publication type (review, meta-analysis, editorial, comment, letter, erratum, protocol, conference abstract, book chapter): 45<br/>E2 Not in vivo rat or mouse (human, other species, in vitro / ex vivo / in silico only): 36<br/>E3 Model not MCAO focal ischaemia (global, photothrombotic, endothelin-1, neonatal hypoxia-ischaemia, haemorrhage, TBI, other organ): 32<br/>E6 Brain tissue outcome clearly not assessed: 18"]
  F["Reports sought for retrieval (n = 1869)"]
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
  "Sample (5 databases)": 2000
 },
 "identified_total": 2000,
 "duplicates_removed": 0,
 "records_screened": 2000,
 "records_to_screen": 2000,
 "records_excluded": 131,
 "excluded_by_code": {
  "E1": 45,
  "E2": 36,
  "E3": 32,
  "E6": 18
 },
 "reports_sought_for_retrieval": 1869,
 "advanced_include": 1783,
 "advanced_unclear": 86,
 "advanced_outside_allowed_languages": 214,
 "agreement": {
  "n": 2000,
  "both_advance": 1861,
  "both_exclude": 123,
  "a_only_advance": 4,
  "b_only_advance": 12,
  "observed_agreement": 0.992,
  "kappa": 0.935,
  "pabak": 0.984,
  "conflicts": 16,
  "resolved_by": {
   "A+B": 1984,
   "ADJ": 16
  }
 },
 "decided_by": {
  "A+B": 1984,
  "ADJ": 16
 }
}
```
