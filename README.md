# PARM reproducibility materials (R5)

This repository contains the public, non-proprietary materials that support the manuscript's reproducibility claims. It is organized as readable files rather than a release archive.

## What is included

- `preprocessing/` contains the Endomondo cleaning implementation and the formula-neutral preparation scripts for the Malaga, Sheridan VO2 and lactate tables.
- `analysis/reproduce_r4.py` and `expected_results/` provide a standard-library numerical check of the archived Malaga comparison summaries. The check validates 195 repeat-level records covering 13 model labels, 3 outcomes and 5 repeats, together with the split and stability audit files.
- `examples/` contains the 15-row worked arithmetic example and its explanation.
- `audit/` contains the reference-verification checklist and a public reproducibility-boundary note.
- `requirements.txt` records the tested analysis environment used for the published numerical artifacts.

## What is not included

The raw datasets are not redistributed. Readers should obtain them from the cited providers under their terms. The frozen cleaned Malaga input is also not uploaded here.

The proprietary PARM feature-construction, model-fitting and figure-generation implementation is not included because it is part of ongoing research. The public materials disclose the preprocessing protocol, model labels, parameters, split design, aggregation rules, expected numerical outputs and worked example. These materials support metric recalculation, preprocessing inspection and a bounded independent implementation. They do not claim complete end-to-end reproduction of every analysis or recovery of the proprietary implementation.

## Numerical Malaga check

Run from the repository root with Python 3.12 or a compatible Python 3 installation:

```sh
python3 analysis/reproduce_r4.py --check
```

The command reads `expected_results/repeat_metrics.csv`, reconstructs the four reported summary files in `r4_values/`, and checks them against `expected_results/r4/`. It does not fit models and does not require the dataset.

The expected output is four `PASS` lines. The checked results correspond to the participant-equal R2 and RMSE summaries reported for the 13-model Malaga comparison.

## Endomondo preprocessing

The Endomondo cleaning procedure is part of data preprocessing and is provided independently of the proprietary PARM implementation. It documents the rule-based screen, Isolation Forest inputs and settings, point-level flagging, KNN imputation and workout-level eligibility filters. Running it requires the public Endomondo V2 input obtained from its provider. The reproducible frozen run flags and imputes 212,691 of 20,093,000 points. The historical cleaning report recorded 212,736 points. The historical pointwise mask and complete historical runtime environment were not retained, so the specific cause of that legacy discrepancy cannot be established. All reported R3 Endomondo analyses use the reproducible frozen preprocessing result.

## Versioning

The repository's current state is identified by its Git commit. No DOI or permanent archive is claimed by this repository.
