"""Prepare public lactate stages and measured targets; no PARM features or models."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from preprocessing_io import write_table_and_audit


def prepare_lactate(raw: pd.DataFrame, stage_duration_min: float = 3.0):
    required = {
        "id",
        "stage",
        "speed (km/h)",
        "max_hr (bpm)",
        "LT (mmol/L)",
        "BLA (mmol/L)",
        "BLAclass",
    }
    missing = sorted(required.difference(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if not np.isfinite(stage_duration_min) or stage_duration_min <= 0:
        raise ValueError("stage_duration_min must be finite and positive")

    frame = raw.copy().sort_values(["id", "stage"], kind="stable").reset_index(drop=True)
    if frame.duplicated(["id", "stage"]).any():
        raise ValueError("Each participant-stage pair must be unique")
    numeric = [
        "stage",
        "speed (km/h)",
        "max_hr (bpm)",
        "LT (mmol/L)",
        "BLA (mmol/L)",
        "BLAclass",
    ]
    if not np.isfinite(frame[numeric].to_numpy(float)).all():
        raise ValueError("Required input columns must be finite")
    if (frame["LT (mmol/L)"] <= 0).any() or (frame["BLA (mmol/L)"] <= 0).any():
        raise ValueError("LT and BLA must be positive")

    frame["elapsed_min"] = np.nan
    for positions in frame.groupby("id", sort=True).indices.values():
        positions = np.asarray(positions, dtype=int)
        stages = frame.loc[positions, "stage"].to_numpy(float)
        if np.any(np.diff(stages) <= 0):
            raise ValueError("Stages must be strictly increasing within participant")
        frame.loc[positions, "elapsed_min"] = (stages - stages[0]) * stage_duration_min
    frame = frame.rename(columns={
        "speed (km/h)": "speed_kmh", "max_hr (bpm)": "heart_rate_bpm",
        "LT (mmol/L)": "lactate_threshold_mmol_l",
        "BLA (mmol/L)": "blood_lactate_mmol_l", "BLAclass": "bla_class"
    })
    frame["log_bla_lt_ratio"] = np.log(
        frame["blood_lactate_mmol_l"] / frame["lactate_threshold_mmol_l"]
    )
    frame["stage_duration_min_assumed"] = float(stage_duration_min)
    work = frame.loc[frame["speed_kmh"] > 0].copy().reset_index(drop=True)
    if work["id"].nunique() < 2:
        raise ValueError("At least two participants with moving stages are required")
    if work["bla_class"].nunique() != 2:
        raise ValueError("BLAclass must contain both classes")
    audit = {"raw_rows": int(len(raw)), "output_rows": int(len(work)),
             "participants": int(work["id"].nunique()),
             "resting_or_nonmoving_rows_excluded": int(len(frame) - len(work)),
             "stage_duration_min_assumed": float(stage_duration_min),
             "time_scope": "Stage-derived elapsed time; within-stage timestamps are unavailable"}
    columns = ["id", "stage", "speed_kmh", "heart_rate_bpm",
               "lactate_threshold_mmol_l", "blood_lactate_mmol_l", "bla_class",
               "elapsed_min", "log_bla_lt_ratio", "stage_duration_min_assumed"]
    return work[columns], audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--stage-duration-min", type=float, default=3.0)
    args = parser.parse_args()
    table, audit = prepare_lactate(pd.read_csv(args.input), args.stage_duration_min)
    write_table_and_audit(table, audit, args.input, args.output, Path(__file__))


if __name__ == "__main__":
    main()
