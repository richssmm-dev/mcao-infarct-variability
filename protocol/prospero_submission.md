# PROSPERO submission — draft content

Prepared from `protocol/protocol_pt.md` (version 0.3, 2026-11-13) and the amendments in its section 16.
PROSPERO is completed in English. Fields marked **[PI]** need information only the PI has.
**Field 5 (stage of the review) is answered truthfully below.** PROSPERO states that it does not accept records
for reviews whose data extraction is complete; this submission may therefore be declined. If it is, the honest
record goes to OSF Registries instead (protocol item 2), and the paper reports a retrospective registration.

---

**1. Review title**
Infarct volume variability in rodent middle cerebral artery occlusion models: a systematic review and
meta-analysis of control groups to inform sample size calculation

**3. Anticipated or actual start date** 2026-11-13 (protocol version 0.3 finalised; searches run 2026-11-17)

**4. Anticipated completion date** **[PI]**

**5. Stage of review at time of this submission** — declared as it stands on the date of submission

| Stage | Started | Completed |
|---|---|---|
| Preliminary searches | Yes | Yes |
| Piloting of the study selection process | Yes | Yes |
| Formal screening of search results against eligibility criteria | Yes | Yes |
| Data extraction | Yes | **Yes** |
| Risk of bias (quality) assessment | Yes | No (in progress) |
| Data analysis | Yes | No (in progress) |

Note to the registry: the protocol was written and version-controlled before data extraction began, and every
subsequent methodological decision was recorded as a dated amendment in the protocol before being applied. The
repository history is public evidence of the sequence. Registration is nevertheless retrospective and is declared
as such in any resulting publication.

**6. Named contact / 7. Review team / 8. Funding / 9. Conflicts of interest / 10. Collaborators** **[PI]**

**11. Review question**
Among control (non-treated, vehicle or equivalent) groups of rodent middle cerebral artery occlusion (MCAO)
studies: (a) what is the expected infarct volume and, above all, its variability (SD and coefficient of variation),
by model stratum, with 95% confidence and prediction intervals; (b) which features of the model, the animals and
the quantification are associated with that variability; (c) what are the mortality and exclusion rates in those
groups.

**12. Searches**
PubMed/MEDLINE and Europe PMC, from inception to 2026-11-17, no language restriction. Full strategies in
`protocol/search_strategies.md` of the repository. Records deduplicated by DOI, PMID and normalised title.

**14. Condition or domain being studied** Focal cerebral ischaemia (ischaemic stroke) modelled in rodents.

**15. Participants/population** Rats and mice undergoing focal cerebral ischaemia by MCA occlusion, in vivo.

**16. Intervention(s), exposure(s)** None. The unit of analysis is the CONTROL group: vehicle, saline, no
treatment, empty vector or non-targeting shRNA, control IgG, or untreated wild-type animals in knockout studies.
In model-characterisation studies every ischaemic group that received no therapeutic intervention is an eligible
control group.

**17. Comparator(s)/control** Not applicable: the review describes control groups rather than comparing arms.

**18. Types of study to be included** Original primary in vivo studies reporting infarct (lesion) volume of at
least one ischaemic control group with a measure of dispersion and the group n. Excluded: reviews, errata,
conference abstracts, re-analyses of public data, global ischaemia, photothrombosis, endothelin-1 models,
neonatal hypoxia-ischaemia, haemorrhage and trauma.

**20. Primary outcome** Variability of the infarct volume of control groups: SD and coefficient of variation
(CV = SD/mean), analysed on the log scale with the bias corrections of Nakagawa et al. (2015).

**21. Secondary outcomes** Mean infarct volume; mortality; exclusion rate and reasons; variability of neurological
scores; reporting quality and risk of bias over time.

**22. Data extraction (selection and coding)**
Title/abstract screening and full-text extraction assisted by a large language model with human oversight, which
is declared in the record and in the publication. Screening of a random sample of 2,000 deduplicated records,
dual and blinded in a pilot (kappa 1.0) and then with quality-control recheck of a random subset (kappa 0.935).
Extraction: one pass on every article and a second independent pass on a random 30% sample (amendment
2026-12-06), with disagreements reconciled against the article text. Control-group values published only in
figures were digitised by a vision language model in two independent readings with adjudication, validated
against values published numerically elsewhere in the same articles (amendment 2026-12-11). One row per control
group; a control group serving several treated groups is extracted once.

**23. Risk of bias assessment** SYRCLE (10 domains; Hooijmans et al. 2014) and CAMARADES (10 items; Macleod et al.
2004), per study. "Not described" is judged unclear, never low risk.

**24. Strategy for data synthesis**
Multilevel random-effects meta-analysis (metafor `rma.mv`, REML, random = ~1 | study/group, Knapp-Hartung).
Effect measures: lnCV and lnSD with bias correction, and raw mean by unit category. Units are not pooled for means;
the dimensionless CV allows a joint analysis with unit as a moderator. Each stratum is reported with its pooled
estimate, 95% confidence interval, 95% prediction interval, variance components and multilevel I². A stratum is
reported only with at least 10 groups from at least 5 studies. Sample-size tables are derived from the pooled CV
and from the upper limit of the prediction interval, using the exact non-central t.

**25. Analysis of subgroups or subsets**
Primary strata: species × unit category × transient or permanent occlusion × occlusion method. Secondary: strain,
sex and occlusion duration band. Meta-regression of lnCV on species, strain, sex, occlusion duration, occlusion
method, anaesthetic, laser Doppler monitoring, quantification method, assessment timepoint, oedema correction,
publication year and CAMARADES score. Pre-specified sensitivity analyses: excluding digitised values; excluding
converted dispersions; both SD/SEM scenarios for ambiguous groups; restricted to studies with laser Doppler;
excluding unresolved plausibility flags; restricted to low risk of bias in at least 5 SYRCLE domains; one control
group per study; including preprints.

**26. Type and method of review** Systematic review and meta-analysis (meta-research).

**27. Language** English. **28. Country** Brazil.

**29. Other registration details** None. **30. Published protocol** Repository, versioned, with dated amendments.

**32. Keywords** middle cerebral artery occlusion; stroke; rodent; control group; coefficient of variation;
sample size; meta-research; reproducibility; SYRCLE; animal experimentation

**34. Current review status** Ongoing — risk of bias assessment and data analysis in progress.

**35. Additional information**
The review is meta-research: the object is the variability of control groups rather than the efficacy of an
intervention. PROSPERO may consider this outside its remit, in which case the record goes to OSF Registries.
