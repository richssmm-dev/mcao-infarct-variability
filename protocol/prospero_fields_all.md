# PROSPERO (animal studies form) — text for every remaining field

Written from `protocol/protocol_pt.md` version 0.3 (2026-11-13), i.e. **the plan as it stood before data
extraction began**, which is what a record started at that time should contain. The four amendments of December
2026 (journal restriction, two-phase sampling, E2 on a 30% sample, assisted digitisation and the inverted
analysis hierarchy) are **not** included here: they are added afterwards as a revision to the published record,
where PROSPERO keeps them in the audit trail, and are reported in the paper. Do not fold them into these fields.

Word limits are given in brackets; counts are of the English text.

---

### Searches  [5–300]

MEDLINE via PubMed and Europe PMC, from inception to 17 November 2026. No language, date or publication-status
restriction. Searches combine terms for the model (middle cerebral artery occlusion, focal cerebral ischaemia,
experimental stroke) with terms for rodents, using database-specific controlled vocabulary and free text. Records
are deduplicated by DOI, PubMed identifier and normalised title. Because the review characterises control groups
rather than a treatment, no intervention terms are used. Reference lists of included studies and of existing
reviews of MCAO models are screened for records the databases missed. Full strategies, with the exact query
strings and the number of records returned by each, are kept in the project repository and deposited with the
record.

### Study design

Checkbox: **Non-randomised studies** (animal experiments are not randomised trials; many do report random
allocation to groups, which is recorded as a risk-of-bias item rather than a design).

*Types of study that will be included [0–250]:* Original primary in vivo studies, of any design, that report the
infarct volume of at least one ischaemic control group together with a measure of dispersion and the group size.
Both studies evaluating a treatment (whose vehicle or untreated arm is the control group of interest) and
model-characterisation studies with no treatment at all are eligible.

*Types of study that will be excluded [0–150]:* Reviews, editorials, errata, retractions, conference abstracts
without full data, re-analyses of previously published datasets, in vitro and ex vivo studies, and in silico
models.

### Link to search strategy

Radio: **A full search strategy is available in the full protocol as described in the Availability of full
protocol section.**

### Human disease modelled  [1–200]

Acute ischaemic stroke caused by occlusion of the middle cerebral artery. In humans this is the most common form
of ischaemic stroke and the one targeted by nearly all neuroprotection trials; it is modelled in rodents by
occluding the middle cerebral artery to produce a focal infarct in the cortex and striatum.

### Animals / Population

*Inclusion criteria [5–200]:* Rats and mice of any strain, sex, age or weight, with or without comorbidities
(hypertension, diabetes, ageing), undergoing in vivo focal cerebral ischaemia by occlusion of the middle cerebral
artery: intraluminal filament (transient or permanent), distal occlusion (electrocoagulation, ligation, clip or
ferric chloride) or embolic occlusion (clot or thrombin). The unit of analysis is the ischaemic control group.

*Exclusion criteria [2–200]:* Species other than rats and mice; global or forebrain ischaemia; photothrombotic
models; endothelin-1 models; neonatal hypoxia-ischaemia; intracerebral or subarachnoid haemorrhage; traumatic
brain injury; in vitro, ex vivo and in silico models.

### Intervention(s) or exposure(s)

*Inclusion criteria [5–200]:* No intervention is evaluated. The exposure of interest is the ischaemic insult
itself in animals that received no therapeutic intervention. Eligible control groups are those given vehicle,
saline, no treatment, an empty vector or non-targeting shRNA, control IgG, or untreated wild-type animals in
knockout studies. In model-characterisation studies (comparing occlusion durations, thrombin doses, surgical
approaches, strains or timepoints), every ischaemic group that received no therapeutic intervention counts as an
eligible control group, one per condition.

*Exclusion criteria [2–200]:* Groups receiving any therapeutic intervention, including pre-conditioning,
cell therapy, gene therapy with an active construct, physical interventions such as hypothermia or exercise, and
any pharmacological agent other than the vehicle. Sham-operated animals, which do not undergo ischaemia, are not
control groups for this review.

### Comparator(s) or control(s)

Radio: **This review does not have any comparator(s) or control(s).**
(The control group is the unit of analysis, not a comparison arm; the review is descriptive of those groups.)

### Other selection criteria or limitations applied  [0–250]

All languages and all publication dates are eligible; records in languages other than English are translated as
needed. Studies stated to duplicate data published elsewhere are excluded, keeping the most complete report.
Preprints are eligible but analysed separately in a sensitivity analysis. A random sample of the deduplicated
records is screened rather than the whole set, because the literature is far larger than the review can process;
the sample is drawn with a fixed seed and the sampling fraction is reported, so that the estimates remain
representative of the literature as a whole.

### Outcome measure(s)

*Inclusion criteria [5–250]:* The primary outcome is the variability of the infarct (lesion) volume of the
control group: the standard deviation and the coefficient of variation (SD divided by the mean). Eligible studies
must report, for at least one control group, a measure of central tendency of the infarct volume, a measure of
dispersion (SD, SEM, confidence interval, interquartile range, range or individual data points) and the group
size, in any unit (mm3, percentage of the ipsilateral or contralateral hemisphere, percentage of the brain, or
area of a single section). Measurement by TTC staining, magnetic resonance imaging or histology is eligible.
Secondary outcomes: mean infarct volume; mortality; number of animals excluded and the reasons; variability of
neurological scores; and the reporting of methodological rigour.

*Exclusion criteria [1–250]:* Studies reporting only representative images without quantification; studies
reporting a mean without any measure of dispersion or without the group size; outcomes other than infarct size,
such as oedema alone, blood flow alone or behavioural scores alone, when no infarct volume is reported.

### Study selection and data extraction

*Procedure for study selection [5–250]:* Records are deduplicated, then a random sample is drawn for screening.
Title and abstract screening is performed against the eligibility criteria, with a pilot on a subset screened in
duplicate and blinded to measure agreement before the main pass, and with a random subset of the main pass
re-screened as quality control; agreement is reported as Cohen's kappa for both. Records judged unclear at title
and abstract go to full text. Full-text assessment applies the same criteria and records one exclusion code per
excluded record. Screening and extraction are performed by a large language model under human supervision, which
is declared in the record and in the publication; the principal investigator resolves disagreements and reviews
flagged records.

*Prioritise the exclusion criteria [5–250]:* When more than one exclusion criterion applies, the highest ranking
one is recorded, in this order: (1) not an original primary study (review, abstract, erratum, duplicate
publication); (2) not an in vivo rat or mouse study; (3) not a middle cerebral artery occlusion model; (4) no
eligible ischaemic control group, that is every ischaemic group received an active intervention; (5) infarct
volume not reported or not quantified; (6) dispersion or group size not reported and not derivable; (7) data
stated to duplicate another included report; (8) other, specified in free text.

### Methods for data extraction  [5–250]

One row per control group, with nested identifiers (study, experiment, group). Data are extracted from the text
and from tables; values presented only in figures are digitised and flagged, and kept in columns separate from
values taken from text or tables, so that any analysis can exclude them. Numbers are copied exactly as printed,
with no rounding or unit conversion at extraction. Extraction is performed by a large language model under human
supervision, with a second independent pass and reconciliation of disagreements against the article text; the
basis of each resolved disagreement is recorded. Agreement is reported per field: kappa for categorical fields,
intraclass correlation and median absolute relative error for numerical fields; any field below 0.80 is
re-extracted. Authors are not contacted for missing data. A control group serving several treated groups is
extracted once.

### Data to be extracted: study design  [5–250]

Study identifier, number of experiments and of control groups per study, experiment label, whether the control
group serves more than one treated group, type of control (vehicle, no treatment, empty vector or non-targeting
shRNA, control IgG, untreated wild-type), whether the group is from a treatment study or a model-characterisation
study, number of animals allocated and analysed, how the group size was reported (exact, range, per-group
statement or derivable), and the role of each measurement when the same animals are measured more than once
(primary measurement, defined as the one closest to 24 hours, or secondary).

### Data to be extracted: animal model  [5–250]

Species, strain, sex, age in weeks, body weight in grams, supplier, and any comorbidity model (hypertension,
diabetes, ageing, none). Occlusion method (intraluminal filament, distal electrocoagulation, distal ligation,
distal clip, distal ferric chloride, embolic clot, embolic thrombin, other), filament type and coating, filament
diameter, occlusion duration in minutes, whether occlusion is permanent or transient, whether reperfusion was
confirmed, whether cerebral blood flow was monitored by laser Doppler and the reduction threshold used,
anaesthetic agent and duration, body temperature control, and whether surgeon experience is reported.

### Data to be extracted: intervention of interest  [5–250]

No therapeutic intervention is extracted, since the unit of analysis is the untreated control group. What is
recorded in its place is the nature of the control condition: the substance and route given to the control
animals (vehicle and its composition, saline, nothing), the timing and frequency of administration relative to
occlusion, and, in model-characterisation studies, the condition that defines the group (occlusion duration,
thrombin dose, surgical approach, strain or assessment timepoint). Whether the control animals underwent any
procedure beyond the occlusion itself, such as anaesthesia for imaging, is also recorded.

### Data to be extracted: primary outcome(s)  [5–250]

Infarct volume of the control group, continuous: mean (or median), dispersion value with its stated type (SD,
SEM, confidence interval, interquartile range, range, individual points, or unclear), and the number of animals
analysed. The unit as printed and a controlled unit category (mm3; percentage of the ipsilateral hemisphere;
percentage of the contralateral hemisphere; percentage of the whole brain; percentage with no stated
denominator; area of a single section; other). Quantification method (TTC, MRI, histology, other), assessment
timepoint in hours, section thickness, and whether oedema correction was applied. Provenance of every value:
page, table or figure, whether it came from text, table or figure, a digitisation flag, an ambiguity flag with a
note, and the extractor's confidence.

### Data to be extracted: secondary outcome(s)  [0–250]

Number of animals that died and number excluded, with the reasons given; whether the study reports mortality and
exclusions at all, including explicit statements of zero. Neurological score: scale used, mean and dispersion for
the control group. Rigour and reporting items at study level: randomisation, allocation concealment, blinding of
surgery, blinded outcome assessment, sample size calculation, pre-specified exclusion criteria, statement of
compliance with ARRIVE, animal welfare approval, funding source and conflict of interest statement.

### Data to be extracted: other  [0–250]

Bibliographic details: digital object identifier, PubMed identifier, first author, year of publication, journal,
country of the corresponding author, and language of the report.

### Risk of bias and/or quality assessment

Checkboxes: **By use of SYRCLE's risk of bias tool** and **By use of the CAMARADES checklist for study quality**.

*Method [5–200]:* Both tools are applied at study level. Each of the ten SYRCLE domains is judged low, high or
unclear risk, with a supporting quotation or reason recorded; "not described" is always judged unclear and never
low, so that reporting over time can be compared. The CAMARADES checklist gives a score from 0 to 10, used as a
continuous moderator in meta-regression. Because the review concerns control groups, performance and detection
domains are interpreted as risk of bias in the estimate of the control group, with unreported post-randomisation
exclusions treated as a threat to the variability estimate. Assessment is performed by a large language model
under human supervision; the principal investigator reviews a random sample and resolves disagreements.

### Strategy for data synthesis

*Planned approach [5–400]:* Quantitative synthesis. Dispersions are standardised to SD before analysis: SEM is
multiplied by the square root of the analysed n; confidence intervals are converted using the t distribution
because groups are small; medians with interquartile range or range are converted to mean and SD by the methods
of Luo and colleagues (2018) and Wan and colleagues (2014). Every conversion is flagged and can be excluded in a
sensitivity analysis. Units are not pooled: means are analysed separately within each unit category, including a
separate category for percentages with no stated denominator. Because the coefficient of variation is
dimensionless, a secondary analysis pools all units with the unit category as a moderator. Plausibility rules
flag, without excluding, values that are implausible: means above 100 per cent of the hemisphere or brain,
coefficients of variation below 0.10 (which suggests a SEM labelled as SD) or above 1.00, volumes outside
plausible species ranges, and analysed numbers exceeding allocated numbers. Flagged groups are reviewed and
reported. Results are presented by stratum, and a stratum receives a pooled estimate only when it contains at
least ten control groups from at least five studies; smaller strata are described without pooling.

*Effect measure [0–250]:* Primary outcome: natural logarithm of the coefficient of variation, with the bias
correction and sampling variance of Nakagawa and colleagues (2015); results are back-transformed to the
coefficient of variation. Also analysed: natural logarithm of the SD with the small-sample bias correction, and
the raw mean within each unit category. Mortality and exclusion: proportions on the logit scale.

*Effect models [0–250]:* Multilevel random-effects models (metafor, rma.mv, restricted maximum likelihood) with
random intercepts for study and for group within study, since many studies contribute more than one control
group. A further experiment level is added when it improves fit by corrected Akaike information criterion. Tests
and confidence intervals use the Knapp-Hartung adjustment. Mortality and exclusion proportions use a binomial
generalised linear mixed model with a study random effect, which accommodates proportions of zero; a
Freeman-Tukey transformation with harmonic-mean back-transformation is reported as a sensitivity analysis.

*Heterogeneity [0–250]:* Reported for every pooled estimate: the variance component at each level, multilevel
I-squared, and a 95 per cent prediction interval. The prediction interval is treated as the primary quantity for
planning a new experiment, since what an investigator needs is the range of variability a new study may face
rather than the average. Residual heterogeneity is reported for each meta-regression model, together with the
proportion of heterogeneity explained.

*Other [0–250]:* A control group serving several treated groups is counted once, so no animal enters the
synthesis twice. Multiplicity across the pre-specified strata and moderators is handled by reporting confidence
intervals rather than by thresholding p-values, and the number of models fitted is stated. Collinearity among
moderators is assessed by the generalised variance inflation factor. Sample size tables are derived from the
pooled coefficient of variation and from the upper limit of the prediction interval, using the exact
non-central t distribution.

### Analysis of subgroups or subsets

*Subgroup analyses [1–250]:* Primary strata, reported as a minimum: species by unit category by permanent or
transient occlusion by occlusion method. Secondary strata: strain, sex, and occlusion duration band (45 minutes
or less, 60, 90, 120 minutes or more). Meta-regression of the log coefficient of variation on species, strain,
sex, occlusion duration, occlusion method, anaesthetic agent, laser Doppler monitoring (yes, no, not reported),
quantification method, assessment timepoint, oedema correction, publication year (centred) and CAMARADES score;
univariate models and one pre-specified multivariable model with species, method, duration, laser Doppler,
quantification and year. Categories with fewer than five groups are pooled as "other"; missing values form a
"not reported" category rather than being imputed in the main analysis.

*Sensitivity [1–250]:* Pre-specified: (1) excluding values digitised from figures; (2) excluding converted
dispersions (SEM, confidence interval, interquartile range); (3) including groups with an ambiguous SD/SEM label
under both scenarios, all SD and all SEM; (4) restricted to studies that monitored cerebral blood flow by laser
Doppler; (5) excluding groups with unresolved plausibility flags; (6) restricted to studies at low risk of bias
in at least five SYRCLE domains; (7) one control group per study, the one with the largest n; (8) including
preprints. Multiple imputation of missing moderators is reported as a further sensitivity analysis.

*Publication bias [1–250]:* Classical publication bias, meaning selection on statistical significance, does not
apply directly to control groups, which are not the object of a significance test. Small-study effects are
nevertheless examined, because selective reporting and unreported attrition could still distort the variability
estimate: a funnel plot of the log coefficient of variation against the inverse square root of n minus one, and a
multilevel Egger regression of the log coefficient of variation on that precision term. A related analysis
compares the log coefficient of variation between studies that report both mortality and exclusions, only one of
them, or neither, adjusted for species, method and unit; the hypothesis is that studies which do not report
attrition appear less variable because the animals lost are the extreme ones.

### Review timeline

*Start date:* 17 November 2026 (protocol version 0.3 completed 13 November 2026; searches run 17 November 2026;
before data extraction began).
*End date:* **[PI]**

### Availability of full protocol

The full protocol, including the exact search strategies, is version-controlled in the project repository, with
every amendment dated. **[PI: give the repository URL, or deposit the protocol PDF with CRD.]**

### Review affiliation  [1–20]  **[PI]**
### Funding source  **[PI]**
