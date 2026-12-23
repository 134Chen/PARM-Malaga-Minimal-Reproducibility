# PARM Malaga Minimal Reproducibility Package

This repository provides the minimal runnable package for the primary 13-model Malaga comparison reported in the PARM manuscript.

## Download and run

Download [`PARM_Malaga_Minimal_Runnable_Analysis_Package.zip`](PARM_Malaga_Minimal_Runnable_Analysis_Package.zip), extract it, and follow the included `README.md`. The package pins its Python dependencies and includes the frozen cleaned Malaga input, analysis entry point, supporting modules, expected results, and the dataset's original license notice.

## What this package reproduces

The complete packaged workflow reruns the primary Malaga participant-held-out comparison using 441,306 rows from 845 participants, five repeated participant-grouped six-fold evaluations, 13 model forms, and 2,000 participant-cluster bootstrap resamples. Its outputs support recalculation of the numerical results shown in the manuscript's Table 2 and Figure 3 (participant-equal out-of-fold R² for all 13 models), and Figure 4 (participant-equal RMSE in original outcome units for the 13-model comparison). The package's expected results are included for exact checks against a run.

A full run was independently executed in Python 3.12. The regenerated repeat metrics (195 rows), split audit (30 rows), and stability summary (39 rows) matched the package's expected-result files exactly. The regenerated repeat metrics also matched the R4 analysis source CSV exactly. Recomputed Figure 3 and Figure 4 summary values matched the published figure-summary CSVs at six decimal places.

## Reproducibility boundary

This package supports rerunning the primary 13-model Malaga comparison and reproducing the numerical content of the stated table and figures. It does not include figure layout/rendering code, so it does not promise pixel-identical figure reproduction. It does not rerun the Endomondo analysis, external VO₂ or lactate analyses, other sensitivity analyses, descriptive figure generation, or the complete manuscript build. It is not a complete end-to-end reproduction package for every result in the article.

## Licensing

The analysis source code in the included package is made available under the MIT License; see [`LICENSE-CODE-MIT.txt`](LICENSE-CODE-MIT.txt). The cleaned Malaga dataset is separately subject to the dataset's original Creative Commons Attribution-NonCommercial-ShareAlike 4.0 terms. The full notice is included inside the ZIP as `DATASET_LICENSE.txt`. The MIT license applies to the analysis code only and does not replace or extend the dataset license.
