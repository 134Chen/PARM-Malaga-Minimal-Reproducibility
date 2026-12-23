# PARM: Malaga minimal reproducibility package (R4)

[Download the analysis ZIP](PARM_Malaga_Minimal_Runnable_Analysis_Package.zip) and extract `PARM_Malaga_R4/`. The package reproduces the numerical results of the main 13-model Malaga comparison for oxygen uptake, ventilation and respiratory exchange ratio.

| R4 main text | Result | Reference file under `expected_results/r4/` |
| --- | --- | --- |
| Table 2 (p. 14) | Mean participant-equal out-of-fold R² | `table_2_r2.csv` |
| Figure 3 (p. 15) | Absolute R², means and ±1 SD | `figure_3_r2.csv` |
| Table 3 (p. 16) | Participant-equal out-of-fold RMSE in original units, mean ± SD | `table_3_rmse.csv` |
| Figure 4 (p. 16) | RMSE, means and ±1 SD | `figure_4_rmse.csv` |

## Check the four outputs

From the extracted directory, run:

```sh
python3.12 analysis/reproduce_r4.py --check
```

This standard-library command aggregates the included 195 repeat-level records (13 models × 3 outcomes × 5 repeats), writes four CSVs to `r4_values/` and checks them against the reference files. SD is the sample standard deviation across five repeats. The two tables and two figures use the same underlying results in different row orders.

## Rerun the models

For an independent fit, follow Section 2 of the enclosed `README.md`. The analysis starts from the frozen cleaned input (441,306 observations, 979 tests, 845 participants) and uses five repeats of six-fold participant-grouped cross-validation. After fitting, use the same aggregation script with `--input results/repeat_metrics.csv --output-dir results/r4 --check`. The ZIP includes the pinned requirements, analysis source, input provenance, expected results and file checksums.

## Scope

Supplementary Table S1 describes the model specifications and Supplementary Section 5 specifies the scope. The package reproduces the numbers in the four items above, not the graphics, the entire sensitivity analysis in Supplementary Figure S2, or the other datasets and analyses in the manuscript. The inner README gives the exact aggregation, precision, checks and limitations.

`SHA256SUMS.txt` next to the ZIP can be used to check the download. The [MIT license](LICENSE-CODE-MIT.txt) applies to analysis code only. The Malaga data retain their separate CC BY-NC-SA 4.0 terms; the full notice is `DATASET_LICENSE.txt` inside the ZIP.
