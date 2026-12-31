"""Tabulate the R4 Malaga results from repeat-level metrics. Standard library only."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / 'expected_results'
SEEDS = {1: 1103, 2: 2207, 3: 3301, 4: 4409, 5: 5501}
TARGETS = {'VO2_mlkg_min': 'mL kg^-1 min^-1', 'VE': 'L min^-1', 'RER': 'dimensionless'}
# Table order. Each entry links the analysis key to the table and figure labels.
MODELS = {
    'baseline': ('Linear baseline (speed, elapsed time, HR)', 'Linear baseline'),
    'strict_multiplicative': ('Strict multiplicative feature', 'Strict multiplication'),
    'relaxed_multiplicative': ('PARM', 'PARM'),
    'efficiency_strong_baseline': ('Rolling efficiency/HR–speed composite', 'Rolling-efficiency composite'),
    'additive_phi': ('Additive bounded state', 'Additive bounded-state'),
    'formula_gain_additive': ('Additive reference gain', 'Reference-gain additive'),
    'cumulative_raw_additive': ('Additive raw cumulative HR load', 'Cumulative-HR raw additive'),
    'cumulative_phi_additive': ('Additive bounded cumulative HR load', 'Cumulative-HR bounded additive'),
    'cumulative_multiplicative': ('Multiplicative cumulative HR load', 'Cumulative-HR multiplicative'),
    'nonlinear_elapsed_time_only': ('Nonlinear elapsed-time-only spline', 'Elapsed-time-only spline'),
    'nonlinear_baseline_spline': ('Nonlinear baseline spline (speed, time, HR)', 'Baseline spline'),
    'nonlinear_history_spline': ('Nonlinear history spline', 'History spline'),
    'nonlinear_interaction_spline': ('Nonlinear speed-by-history interaction spline', 'Interaction spline'),
}
# One-based table row numbers, top to bottom in both figures.
PLOT_ORDER = (13, 12, 11, 3, 4, 5, 6, 7, 8, 9, 2, 1, 10)


def read_metrics(path):
    records = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            target, model, repeat = row['target'], row['model'], int(row['repeat'])
            key = target, model, repeat
            if (target not in TARGETS or model not in MODELS or repeat not in SEEDS
                    or int(row['seed']) != SEEDS[repeat] or key in records
                    or row['training_weighting'] != 'participant_equal'
                    or row['family'] != 'participant_equal'):
                raise ValueError(f'{path}:{i}: unexpected or duplicate record {key}; check seeds and weighting')
            r2 = float(row['participant_equal_r2'])
            rmse = float(row['participant_equal_rmse'])
            if not (math.isfinite(r2) and math.isfinite(rmse) and rmse >= 0):
                raise ValueError(f'{path}:{i}: invalid metrics for {key}')
            records[key] = (r2, rmse)
    if len(records) != len(SEEDS) * len(MODELS) * len(TARGETS):
        raise ValueError(f'Found {len(records)} records. Need 195 (3 outcomes × 13 models × 5 repeats).')
    return records


def summarize(records):
    table2 = [['model', 'model_label', *TARGETS]]
    table3 = [['model', 'model_label', *TARGETS]]
    columns = ['target', 'model', 'figure_label', 'unit', 'mean', 'sample_sd', 'point_label']
    fig3, fig4 = [columns], [columns]
    stats = {}
    for model, (name, _) in MODELS.items():
        r2_cells, rmse_cells = [], []
        for target in TARGETS:
            pairs = [records[target, model, rep] for rep in SEEDS]
            r2, rmse = zip(*pairs)
            stats[target, model] = (mean(r2), stdev(r2)), (mean(rmse), stdev(rmse))
            (score, _), (error, sd) = stats[target, model]
            places = 6 if target == 'RER' else 4
            r2_cells.append(f'{score:.6f}')
            rmse_cells.append(f'{error:.{places}f} ± {sd:.{places}f}')
        table2.append([model, name, *r2_cells])
        table3.append([model, name, *rmse_cells])
    for target, unit in TARGETS.items():
        for index in PLOT_ORDER:
            model = list(MODELS)[index - 1]
            for rows, (value, sd), units in zip((fig3, fig4), stats[target, model], ('dimensionless', unit)):
                rows.append([target, model, MODELS[model][1], units,
                             f'{value:.10f}', f'{sd:.10f}', f'{value:.4f}'])
    return {'table_2_r2.csv': table2, 'table_3_rmse.csv': table3,
            'figure_3_r2.csv': fig3, 'figure_4_rmse.csv': fig4}


def check(name, rows):
    with (EXPECTED / 'r4' / name).open(encoding='utf-8-sig', newline='') as src:
        reference = list(csv.reader(src))
    if not reference or reference[0] != rows[0] or len(reference) != len(rows):
        raise ValueError(f'{name}: reference header or row count mismatch')
    for line, (actual, wanted) in enumerate(zip(rows[1:], reference[1:]), 2):
        if len(actual) != len(wanted):
            raise ValueError(f'{name}:{line}: column count mismatch')
        for column, a, b in zip(rows[0], actual, wanted):
            if column in ('mean', 'sample_sd') and abs(float(a) - float(b)) <= 1e-8:
                continue
            if a != b:
                raise ValueError(f'{name}:{line}: {column}: obtained {a!r}, expected {b!r}')
    print(f'PASS: {name} ({len(rows) - 1} rows)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=EXPECTED / 'repeat_metrics.csv')
    parser.add_argument('--output-dir', type=Path, default=Path('r4_values'))
    parser.add_argument('--check', action='store_true', help='Compare all four CSVs with expected_results/r4')
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to(EXPECTED.resolve()):
        parser.error('Choose an output directory outside expected_results.')
    try:
        results = summarize(read_metrics(args.input))
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, rows in results.items():
            with (args.output_dir / name).open('w', encoding='utf-8', newline='') as stream:
                csv.writer(stream, lineterminator='\n').writerows(rows)
        print(f'{args.input}: 195 records → {args.output_dir}')
        if args.check:
            for name, rows in results.items():
                check(name, rows)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
