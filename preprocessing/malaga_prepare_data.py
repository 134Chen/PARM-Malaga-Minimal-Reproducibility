"""Build the formula-neutral Malaga analysis table from the raw CSV files."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


MIN_TEST_POINTS = 160

OUTPUT_COLUMNS = (
    "time",
    "Speed",
    "HR",
    "VO2",
    "VCO2",
    "RR",
    "VE",
    "ID_test",
    "ID",
    "Age",
    "Weight",
    "Height",
    "Sex",
    "Humidity",
    "Temperature",
    "speed_ms",
    "VO2_mlkg_min",
    "RER",
    "relative_time",
    "HR_rel",
    "VO2_mlkg_min_rel",
    "VE_rel",
    "RER_rel",
    "Speed_rel",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def robust_within_test_scale(values: pd.Series) -> pd.Series:
    """Scale by the within-test 5th and 95th percentiles and clip to [0, 1]."""
    lower, upper = values.quantile([0.05, 0.95])
    width = float(upper - lower)
    if not np.isfinite(width) or width <= 0:
        raise ValueError("Within-test 5th and 95th percentiles must differ")
    return ((values - lower) / width).clip(0.0, 1.0)


def prepare_malaga(
    measures: pd.DataFrame,
    subjects: pd.DataFrame,
    minimum_test_points: int = MIN_TEST_POINTS,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean measurements and retain the graded phase through first peak speed."""
    measures = measures.copy()
    subjects = subjects.copy()
    measures["_source_row"] = np.arange(len(measures), dtype=np.int64)

    if subjects["ID_test"].duplicated().any():
        raise ValueError("subject-info.csv must have one row per ID_test")
    merged = measures.merge(
        subjects,
        on=["ID", "ID_test"],
        how="left",
        validate="many_to_one",
    )
    if merged["Weight"].isna().any():
        missing = int(merged.loc[merged["Weight"].isna(), "ID_test"].nunique())
        raise ValueError(f"Missing subject information for {missing} tests")

    merged["speed_ms"] = merged["Speed"] / 3.6
    merged["VO2_mlkg_min"] = merged["VO2"] / merged["Weight"]
    merged["RER"] = merged["VCO2"] / merged["VO2"]

    valid = (
        merged["Speed"].gt(0.0)
        & merged["HR"].between(40.0, 230.0)
        & merged["VO2"].between(50.0, 7000.0)
        & merged["VCO2"].between(50.0, 8000.0)
        & merged["RR"].between(2.0, 120.0)
        & merged["VE"].between(1.0, 250.0)
        & merged["VO2_mlkg_min"].between(1.0, 100.0)
        & merged["RER"].between(0.5, 1.5)
    )
    filtered = merged.loc[valid].copy()

    parts: list[pd.DataFrame] = []
    short_tests = 0
    for _, test in filtered.groupby("ID_test", sort=False):
        test = test.sort_values(["time", "_source_row"], kind="stable").copy()
        first_peak_time = float(
            test.loc[test["Speed"].eq(test["Speed"].max()), "time"].iloc[0]
        )
        test = test[test["time"] <= first_peak_time].copy()
        if len(test) < minimum_test_points:
            short_tests += 1
            continue

        duration = float(test["time"].iloc[-1] - test["time"].iloc[0])
        if duration <= 0:
            raise ValueError(f"Non-positive duration for test {test['ID_test'].iloc[0]}")
        test["relative_time"] = (
            test["time"] - float(test["time"].iloc[0])
        ) / duration
        for source in ("HR", "VO2_mlkg_min", "VE", "RER", "Speed"):
            test[f"{source}_rel"] = robust_within_test_scale(test[source])
        parts.append(test)

    if not parts:
        raise ValueError("No valid Malaga tests remained after cleaning")
    output = pd.concat(parts, ignore_index=True)[list(OUTPUT_COLUMNS)]
    if not np.isfinite(
        output[
            [
                "time",
                "Speed",
                "HR",
                "VO2",
                "VCO2",
                "RR",
                "VE",
                "speed_ms",
                "VO2_mlkg_min",
                "RER",
                "relative_time",
                "HR_rel",
                "VO2_mlkg_min_rel",
                "VE_rel",
                "RER_rel",
                "Speed_rel",
            ]
        ].to_numpy(float)
    ).all():
        raise FloatingPointError("Non-finite values remained in the Malaga table")

    audit = {
        "raw_rows": int(len(measures)),
        "raw_tests": int(measures["ID_test"].nunique()),
        "rows_after_point_filters": int(len(filtered)),
        "tests_below_minimum_points": int(short_tests),
        "output_rows": int(len(output)),
        "output_tests": int(output["ID_test"].nunique()),
        "output_participants": int(output["ID"].nunique()),
    }
    return output, audit


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--measures", type=Path, required=True)
    parser.add_argument("--subjects", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    measures = pd.read_csv(args.measures)
    subjects = pd.read_csv(args.subjects)
    output, audit = prepare_malaga(measures, subjects)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_parquet(args.output, index=False)

    manifest = {
        **audit,
        "minimum_test_points": MIN_TEST_POINTS,
        "measures": args.measures.name,
        "measures_sha256": sha256_file(args.measures),
        "subjects": args.subjects.name,
        "subjects_sha256": sha256_file(args.subjects),
        "output": args.output.name,
        "output_sha256": sha256_file(args.output),
        "script": Path(__file__).name,
        "script_sha256": sha256_file(Path(__file__).resolve()),
    }
    manifest_path = args.output.with_suffix(".manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
