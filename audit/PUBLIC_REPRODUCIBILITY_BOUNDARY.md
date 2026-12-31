# Public reproducibility boundary

## Supported checks

| Component | Public material | Supported check |
|---|---|---|
| Endomondo preprocessing | Cleaning script and documented parameters | Independent rerun from the provider's public input to the current frozen cleaning result |
| Malaga numerical summaries | 195 repeat-level records, split audit, stability summary and standard-library checker | Recalculation of Tables 2–3 and the corresponding R2/RMSE summary files |
| Sheridan VO2 preparation | Formula-neutral preparation script | Rebuild of the preparation table from the provider-supplied table |
| Lactate preparation | Formula-neutral stage preparation script | Rebuild of the stage-level preparation table from the public CSV |
| Malaga preparation | Formula-neutral raw-table preparation script | Rebuild of the cleaned analysis-table schema when the provider files are available |
| Worked example | 15 synthetic rows and explanation | Arithmetic inspection of the disclosed state and derived columns |
| References | `REFERENCE_VERIFICATION_R3.md` | Metadata and claim-to-source audit described in that file |

## Deliberately excluded

Raw datasets, the frozen cleaned Malaga input, row-level predictions for every model, complete historical Endomondo pointwise masks, the historical execution environment and the proprietary PARM feature-construction and model-fitting source are not distributed here.

The exclusion of the PARM implementation is an intellectual-property and ongoing-research boundary. It is not a claim that the method is impossible to implement independently. The public materials provide the definitions, parameters, split structures, aggregation rules and numerical checks needed for a bounded independent implementation and for verification of the reported summaries.
