"""
Clean Endomondo V2 time-series data with Isolation Forest and multivariate KNN.

The raw parquet is left unchanged. This script creates a derived parquet in
which anomalous HR/speed/altitude time points are set to NaN and imputed within
each workout using multivariate KNN over HR, speed, altitude, and relative time.
"""
from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import KNNImputer
from sklearn.preprocessing import RobustScaler


ARRAY_COLS = ["heart_rate", "speed", "altitude", "timestamp"]
VALUE_COLS = ["heart_rate", "speed", "altitude"]


def _arr(x) -> np.ndarray:
    return np.asarray(x, dtype=float)


def robust_dt(timestamps: np.ndarray) -> np.ndarray:
    dt = np.diff(timestamps, prepend=timestamps[0]).astype(float)
    positive = dt[(dt > 0) & (dt < 120)]
    fallback = float(np.median(positive)) if len(positive) else 1.0
    return np.where((dt > 0) & (dt < 120), dt, fallback)


def build_point_table(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    rows = []
    diagnostics = {
        "raw_workouts": int(len(df)),
        "raw_points": 0,
        "pre_flag_points": 0,
        "bad_dt_points": 0,
    }
    for ridx, row in df.iterrows():
        hr = _arr(row["heart_rate"])
        speed = _arr(row["speed"])
        altitude = _arr(row["altitude"])
        timestamp = _arr(row["timestamp"])
        n = min(len(hr), len(speed), len(altitude), len(timestamp))
        hr = hr[:n]
        speed = speed[:n]
        altitude = altitude[:n]
        timestamp = timestamp[:n]

        dt_raw = np.diff(timestamp, prepend=timestamp[0]).astype(float)
        dt = robust_dt(timestamp)
        rel_time = (timestamp - timestamp[0]) / max(timestamp[-1] - timestamp[0], 1.0)
        accel = np.diff(speed, prepend=speed[0]) / np.maximum(dt, 1e-6)
        grade_proxy = np.diff(altitude, prepend=altitude[0]) / np.maximum(speed * dt / 3.6, 1.0)

        pre_flag = (
            (hr < 35)
            | (hr > 225)
            | (speed < 0)
            | (speed > 45)
            | (altitude < -500)
            | (altitude > 9000)
            | (np.abs(accel) > 6)
            | (np.abs(grade_proxy) > 0.75)
            | ~np.isfinite(hr)
            | ~np.isfinite(speed)
            | ~np.isfinite(altitude)
        )
        bad_dt = (dt_raw <= 0) | (dt_raw >= 120) | ~np.isfinite(dt_raw)
        diagnostics["raw_points"] += int(n)
        diagnostics["pre_flag_points"] += int(pre_flag.sum())
        diagnostics["bad_dt_points"] += int(bad_dt.sum())

        rows.append(
            pd.DataFrame(
                {
                    "row_index": ridx,
                    "point_index": np.arange(n, dtype=np.int16),
                    "workout_id": int(row["workout_id"]),
                    "workout_type": str(row["workout_type"]),
                    "duration_min": float(row["duration_min"]),
                    "hr": hr,
                    "speed": speed,
                    "altitude": altitude,
                    "rel_time": rel_time,
                    "dt": dt,
                    "accel": accel,
                    "grade_proxy": grade_proxy,
                    "pre_flag": pre_flag,
                    "bad_dt": bad_dt,
                }
            )
        )
    return pd.concat(rows, ignore_index=True), diagnostics


def fit_iforest(points: pd.DataFrame, contamination: float, sample_size: int, random_state: int) -> np.ndarray:
    feature_cols = ["hr", "speed", "altitude", "rel_time", "dt", "accel", "grade_proxy", "duration_min"]
    usable = points[feature_cols].replace([np.inf, -np.inf], np.nan).dropna()
    if len(usable) > sample_size:
        train = usable.sample(sample_size, random_state=random_state)
    else:
        train = usable
    scaler = RobustScaler()
    x_train = scaler.fit_transform(train)
    model = IsolationForest(
        n_estimators=240,
        contamination=contamination,
        max_samples=min(20000, len(train)),
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(x_train)
    x_all = scaler.transform(points[feature_cols].replace([np.inf, -np.inf], np.nan).fillna(usable.median()))
    return model.predict(x_all) == -1


def impute_workout(group: pd.DataFrame, n_neighbors: int) -> tuple[np.ndarray, dict[str, int]]:
    mat = group[["hr", "speed", "altitude", "rel_time"]].to_numpy(dtype=float, copy=True)
    anomalous = group["anomaly"].to_numpy(dtype=bool)
    mat[anomalous, :3] = np.nan

    missing_before = np.isnan(mat[:, :3]).sum(axis=0).astype(int)
    if np.isnan(mat[:, :3]).any():
        finite_rows = np.isfinite(mat[:, :3]).all(axis=1)
        if finite_rows.sum() >= max(2, n_neighbors):
            # KNNImputer uses nan-aware distances. Put variables on comparable
            # scales so altitude does not dominate HR/speed and avoid numeric
            # warnings in the distance matrix.
            scale = np.array([40.0, 8.0, 100.0, 1.0])
            offset = np.array([120.0, 8.0, np.nanmedian(mat[:, 2]), 0.0])
            offset = np.where(np.isfinite(offset), offset, np.array([120.0, 8.0, 0.0, 0.0]))
            scaled = (mat - offset) / scale
            imputer = KNNImputer(n_neighbors=min(n_neighbors, int(finite_rows.sum())), weights="distance")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                imputed = imputer.fit_transform(scaled) * scale + offset
        else:
            imputed = mat.copy()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                col_means = np.nanmean(imputed[:, :3], axis=0)
            fallback = np.array([140.0, 8.0, 0.0])
            col_means = np.where(np.isfinite(col_means), col_means, fallback)
            for j in range(3):
                imputed[np.isnan(imputed[:, j]), j] = col_means[j]
    else:
        imputed = mat

    imputed[:, 0] = np.clip(imputed[:, 0], 35.0, 225.0)
    imputed[:, 1] = np.clip(imputed[:, 1], 0.0, 45.0)
    imputed[:, 2] = np.clip(imputed[:, 2], -500.0, 9000.0)

    return imputed[:, :3], {
        "hr_missing_before": int(missing_before[0]),
        "speed_missing_before": int(missing_before[1]),
        "altitude_missing_before": int(missing_before[2]),
    }


def rebuild_dataframe(
    raw: pd.DataFrame, points: pd.DataFrame, n_neighbors: int
) -> tuple[pd.DataFrame, dict[str, int | float]]:
    cleaned = raw.copy(deep=True)
    report = {
        "anomalous_points": int(points["anomaly"].sum()),
        "anomalous_workouts": int(points.loc[points["anomaly"], "workout_id"].nunique()),
        "hr_imputed_values": 0,
        "speed_imputed_values": 0,
        "altitude_imputed_values": 0,
    }

    for ridx, group in points.groupby("row_index", sort=False):
        imputed, counts = impute_workout(group, n_neighbors=n_neighbors)
        report["hr_imputed_values"] += counts["hr_missing_before"]
        report["speed_imputed_values"] += counts["speed_missing_before"]
        report["altitude_imputed_values"] += counts["altitude_missing_before"]

        cleaned.at[ridx, "heart_rate"] = imputed[:, 0].astype(np.float32).tolist()
        cleaned.at[ridx, "speed"] = imputed[:, 1].astype(np.float32).tolist()
        cleaned.at[ridx, "altitude"] = imputed[:, 2].astype(np.float32).tolist()

        cleaned.at[ridx, "hr_mean"] = float(np.mean(imputed[:, 0]))
        cleaned.at[ridx, "hr_std"] = float(np.std(imputed[:, 0]))
        cleaned.at[ridx, "hr_min"] = float(np.min(imputed[:, 0]))
        cleaned.at[ridx, "hr_max"] = float(np.max(imputed[:, 0]))
        cleaned.at[ridx, "speed_mean"] = float(np.mean(imputed[:, 1]))
        cleaned.at[ridx, "speed_max"] = float(np.max(imputed[:, 1]))
        cleaned.at[ridx, "altitude_gain"] = float(np.nansum(np.maximum(np.diff(imputed[:, 2], prepend=imputed[0, 2]), 0)))

    return cleaned, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--analysis-output", help="Optional parquet of workouts passing the manuscript analysis filters")
    parser.add_argument("--contamination", type=float, default=0.01)
    parser.add_argument("--sample-size", type=int, default=250000)
    parser.add_argument("--knn-neighbors", type=int, default=5)
    parser.add_argument("--random-state", type=int, default=42)
    args = parser.parse_args()

    raw = pd.read_parquet(args.input)
    points, diagnostics = build_point_table(raw)
    iforest_flag = fit_iforest(
        points,
        contamination=args.contamination,
        sample_size=args.sample_size,
        random_state=args.random_state,
    )
    points["iforest_flag"] = iforest_flag
    points["anomaly"] = points["pre_flag"] | points["iforest_flag"]

    cleaned, impute_report = rebuild_dataframe(raw, points, n_neighbors=args.knn_neighbors)

    out_path = Path(args.output)
    report_path = Path(args.report)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_parquet(out_path, index=False)

    active_mask = (
        cleaned["sport"].astype(str).str.lower().eq("run")
        & (cleaned["data_points"] >= 300)
        & (cleaned["duration_min"] >= 20)
        & cleaned["hr_mean"].between(120, 195)
        & cleaned["speed_mean"].between(3.0, 22.0)
        & cleaned["speed_max"].between(5.0, 35.0)
    )

    report = {
        "input": Path(args.input).name,
        "output": out_path.name,
        "contamination": args.contamination,
        "sample_size": args.sample_size,
        "knn_neighbors": args.knn_neighbors,
        **diagnostics,
        "iforest_flag_points": int(points["iforest_flag"].sum()),
        "combined_anomaly_points": int(points["anomaly"].sum()),
        "combined_anomaly_rate": float(points["anomaly"].mean()),
        **impute_report,
        "active_records_after_original_filters": int(active_mask.sum()),
        "active_users_after_original_filters": int(cleaned.loc[active_mask, "user_id"].nunique()),
        "rows_with_any_anomaly": int(points.loc[points["anomaly"], "row_index"].nunique()),
    }
    if args.analysis_output:
        analysis_path = Path(args.analysis_output)
        analysis_path.parent.mkdir(parents=True, exist_ok=True)
        cleaned.loc[active_mask].to_parquet(analysis_path, index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
