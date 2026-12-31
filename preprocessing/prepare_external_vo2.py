"""Prepare the supplied public VO2 table; no PARM features or predictive models."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from preprocessing_io import write_table_and_audit

ACTIVITIES = ("TMrunning", "ODrunning")

def clock_seconds(values: pd.Series) -> np.ndarray:
    """Parse a time-of-day column into finite seconds after midnight."""
    parsed = pd.to_timedelta(values.astype(str), errors="coerce")
    seconds = parsed.dt.total_seconds().to_numpy(float)
    if not np.isfinite(seconds).all():
        raise ValueError("IMUTime contains unparseable values")
    return seconds



def prepare_external_vo2(input_path: Path):
    if not input_path.exists():
        raise FileNotFoundError(input_path)
    raw = pd.read_csv(input_path)
    required = {
        "SubjectID",
        "SubjectVisit",
        "Activity",
        "IMUTime",
        "Speedkmh",
        "ZephyrHR",
        "ZephyrBR",
        "VO2rest",
        "VO2max",
        "COSMEDVO2KgmLminKg31avg",
    }
    missing = sorted(required - set(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    raw = raw.copy()
    raw["source_row"] = np.arange(len(raw), dtype=int)
    selected = raw[raw["Activity"].isin(ACTIVITIES)].copy()
    n_activity_rows = len(selected)

    numeric_columns = [
        "Speedkmh",
        "ZephyrHR",
        "ZephyrBR",
        "VO2rest",
        "VO2max",
        "COSMEDVO2KgmLminKg31avg",
    ]
    numeric = selected[numeric_columns].apply(pd.to_numeric, errors="coerce")
    finite_mask = np.isfinite(numeric.to_numpy(float)).all(axis=1)
    denominator_mask = numeric["VO2max"].gt(numeric["VO2rest"])
    positive_hr_mask = numeric["ZephyrHR"].gt(0.0)
    valid_mask = finite_mask & denominator_mask & positive_hr_mask
    n_invalid_numeric_or_outcome = int((~(finite_mask & denominator_mask)).sum())
    n_nonpositive_hr = int(((finite_mask & denominator_mask) & ~positive_hr_mask).sum())
    selected = selected.loc[valid_mask].copy()
    selected[numeric_columns] = numeric.loc[valid_mask, numeric_columns]

    source_columns = [column for column in raw.columns if column != "source_row"]
    duplicate_mask = selected.duplicated(subset=source_columns, keep="first")
    n_exact_duplicates = int(duplicate_mask.sum())
    selected = selected.loc[~duplicate_mask].copy()

    selected["session_id"] = (
        selected["SubjectID"].astype(str)
        + "|"
        + selected["SubjectVisit"].astype(str)
        + "|"
        + selected["Activity"].astype(str)
    )
    selected["clock_seconds"] = clock_seconds(selected["IMUTime"])
    selected = selected.sort_values(
        ["session_id", "clock_seconds", "source_row"], kind="stable"
    ).reset_index(drop=True)

    relative_time = np.full(len(selected), np.nan, dtype=float)
    duplicate_intervals = 0
    for positions in selected.groupby("session_id", sort=False).indices.values():
        positions = np.asarray(positions, dtype=int)
        timestamps = selected.iloc[positions]["clock_seconds"].to_numpy(float)
        intervals = np.diff(timestamps)
        if np.any(intervals < 0):
            raise AssertionError("Session time is not monotone after stable sorting")
        duplicate_intervals += int(np.count_nonzero(intervals == 0.0))
        duration = float(timestamps[-1] - timestamps[0])
        if duration <= 0.0:
            raise ValueError("Each session must have positive elapsed duration")
        relative_time[positions] = (timestamps - timestamps[0]) / duration
    selected["relative_time"] = relative_time
    selected["vo2_reserve"] = (
        selected["COSMEDVO2KgmLminKg31avg"] - selected["VO2rest"]
    ) / (selected["VO2max"] - selected["VO2rest"])
    columns = ["source_row", "SubjectID", "SubjectVisit", "Activity", "IMUTime",
               "Speedkmh", "ZephyrHR", "ZephyrBR", "VO2rest", "VO2max",
               "COSMEDVO2KgmLminKg31avg", "session_id", "clock_seconds",
               "relative_time", "vo2_reserve"]
    audit = {
        "raw_rows": int(len(raw)), "selected_activity_rows": int(n_activity_rows),
        "invalid_numeric_or_vo2_denominator_rows_removed": n_invalid_numeric_or_outcome,
        "nonpositive_hr_rows_removed": n_nonpositive_hr,
        "exact_duplicate_rows_removed": n_exact_duplicates,
        "output_rows": int(len(selected)),
        "participants": int(selected["SubjectID"].nunique()),
        "sessions": int(selected["session_id"].nunique()),
        "duplicate_time_intervals": duplicate_intervals,
        "input_scope": "Dataset-provider preprocessed table, not raw sensor streams"
    }
    return selected[columns], audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    table, audit = prepare_external_vo2(args.input)
    write_table_and_audit(table, audit, args.input, args.output, Path(__file__))


if __name__ == "__main__":
    main()
