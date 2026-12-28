# Setup errors of two intracranial stereotactic workflows — data and code

This repository contains the de-identified dataset and the analysis code for the manuscript:

**Setup Errors of Two Intracranial Stereotactic Workflows With Different Immobilization: A Cone-Beam CT Analysis of Translational and Rotational Errors**
(Frontiers in Oncology, Radiation Oncology; manuscript 2029513)

## Contents

```
data/S1_Data.xlsx     de-identified record-level data (5 sheets)
code/analysis.py      reproduces Tables 2-4 and Supplementary Table S3
code/flow_figure.py   reproduces the participant-flow figure (Figure 1)
outputs/              outputs of analysis.py (csv)
```

### data/S1_Data.xlsx

| sheet | contents | rows |
|---|---|---|
| `Data_dictionary` | variable definitions, units, sign convention, provenance | 15 |
| `Data_S1a_CBCT_setup_errors` | one row per pre-treatment kV CBCT: patient code, workflow, fraction, signed and absolute error for three translations (cm) and three rotations (deg) | 273 |
| `Data_S1b_MV_two_observers` | one row per megavoltage portal image at a non-coplanar couch angle, with two independent blinded observer readings; the fraction is complete for all 69 images (24 patient-fraction combinations) | 69 |
| `Data_S1c_patients` | one row per patient: code, workflow, age, sex, primary tumour, number of intracranial lesions, PGTV volume (cm3, sum over all lesions), prescribed dose (Gy), dose per fraction (Gy) and planning margin (mm) | 56 |
| `Data_S1d_post_treatment_CBCT` | nine fractions in five patients in which a CBCT was also acquired after delivery: pre-treatment and post-treatment value of all six components | 9 |

The post-treatment sheet is descriptive only: it holds the nine fractions (five HyperArc patients)
in which a CBCT was acquired after the end of delivery, with the corresponding pre-treatment
measurement of the same fraction, so that the summary in Supplementary Table S2 can be recomputed.

Cohort: 56 patients treated between January and August 2025 in one department
(26 HyperArc with an SRS-dedicated immobilization system; 30 conventional IMRT with a
multifunction head-and-neck system). Records: 273 pre-treatment CBCT (139 HyperArc, 134 IMRT)
and 69 non-coplanar megavoltage images in 6 patients.

**De-identification.** Patient codes (HA-01…HA-26, IMRT-01…IMRT-30) replace names; hospital
numbers and dates are not included. The mapping to the clinical record is held by the
corresponding author and is not part of this repository.

## Version

Version 1.3.0 (tagged `v1.3.0`) corresponds to the revised manuscript: `Data_S1c_patients` now contains the patient-level characteristics of Table 1 and the fraction in `Data_S1b_MV_two_observers` is complete and gives 25 patient-fraction combinations.

## Reproducing the results

```
pip install numpy scipy openpyxl
python code/analysis.py
```

`analysis.py` prints the cohort counts and writes:

- `outputs/table2.csv` — per-fraction and per-patient comparison of absolute errors
  (mean ± SD, median (IQR), Mann-Whitney p at both levels, rank-biserial r)
- `outputs/table3.csv` — mean error (M), systematic component (Σ) and random component (σ)
  from signed values, with Σ corrected for the number of fractions per patient
  (Σ = sqrt(Var(mean_i) − σ²·mean(1/n_i)); σ is the pooled within-patient SD)
- `outputs/table4.csv` — non-coplanar errors by couch angle (45°, 315°, 90°) and combined
- `outputs/tableS3.csv` — sensitivity analyses: five analysis sets (primary; excluding non-metastatic
targets; excluding translational errors of 1.0 cm or more; excluding pitch or roll values of
exactly 3.0 degrees; excluding the patient treated in one fraction) × per-fraction and per-patient
levels

Key values reproduced: anterior-posterior 0.107 ± 0.168 vs 0.056 ± 0.052 cm
(p < 0.001 per fraction and per patient); superior-inferior 0.101 ± 0.095 vs 0.172 ± 0.136 cm;
yaw 0.535 ± 0.532 vs 1.246 ± 1.111°; 3D vector 0.228 ± 0.219 vs 0.226 ± 0.130 cm (p = 0.240).

## Analysis notes

- The unit of the primary analysis is the patient (one mean per patient, 26 vs 30), because
  several CBCT records per patient are not independent. Per-fraction results are secondary.
- Non-parametric tests are used throughout (all six components deviate from normality).
  Bonferroni threshold for six axes: α = 0.0083.
- The two non-coplanar subsets are descriptive only: 69 MV images come from 6 patients and
  31 of them from one patient; no test of angle dependence is interpreted.
- Three patients had a non-metastatic target; the sensitivity analysis excluding them is in
  `outputs/tableS3.csv`.

## Licence

- Data (`data/`): CC BY 4.0
- Code (`code/`): MIT

## Citation

If you use these data, please cite the article above. Repository version: see `CITATION.cff`
and the release tag.
