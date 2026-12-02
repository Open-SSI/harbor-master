#!/usr/bin/env python3
"""Extract plotted component pairs from one CHIPS-FF analyzer result directory."""

import argparse
import csv
import json
import zipfile
from pathlib import Path


FORCE_FILE = "AI-MLFF-forces-mlearn_Ge-test-multimae.csv.zip"
STRESS_FILE = "AI-MLFF-stresses-mlearn_Ge-test-multimae.csv.zip"
INFO_FILE = "mlearn_mace_job_info.json"
AXES = ("x", "y", "z")
TENSOR_TERMS = (
    ("xx", 0, 0, 1), ("yy", 1, 1, 1), ("zz", 2, 2, 1),
    ("xy / yx", 0, 1, 2), ("xz / zx", 0, 2, 2), ("yz / zy", 1, 2, 2),
)


def _read_row(path, expected_csv):
    with zipfile.ZipFile(path) as archive:
        if archive.namelist() != [expected_csv]:
            raise ValueError(f"{path.name} must contain only {expected_csv}")
        with archive.open(expected_csv) as stream:
            rows = list(csv.DictReader(line.decode("utf-8") for line in stream))
    if len(rows) != 1 or rows[0].get("id") != "Ge-169":
        raise ValueError(f"{path.name} must contain exactly the Ge-169 result row")
    return rows[0]


def _values(text):
    values = [float(value) for value in text.split(";")]
    if not all(value == value and abs(value) != float("inf") for value in values):
        raise ValueError("Non-finite component value in source output")
    return values


def extract(run_dir, output_dir):
    run_dir, output_dir = Path(run_dir), Path(output_dir)
    force = _read_row(run_dir / FORCE_FILE, FORCE_FILE.removesuffix(".zip"))
    stress = _read_row(run_dir / STRESS_FILE, STRESS_FILE.removesuffix(".zip"))
    info = json.loads((run_dir / INFO_FILE).read_text())
    force_target, force_prediction = _values(force["target"]), _values(force["prediction"])
    stress_target, stress_prediction = _values(stress["target"]), _values(stress["prediction"])
    if len(force_target) != 36 or len(force_prediction) != 36:
        raise ValueError("Expected 36 force components from 12 atoms × 3 axes")
    if len(stress_target) != 9 or len(stress_prediction) != 9:
        raise ValueError("Expected the nine row-major stress tensor entries")
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "force_components.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["record_id", "atom_index", "axis", "component_index", "target_eV_per_A", "prediction_eV_per_A"], lineterminator="\n")
        writer.writeheader()
        for index, (target, prediction) in enumerate(zip(force_target, force_prediction)):
            atom_index, axis_index = divmod(index, 3)
            writer.writerow({"record_id": "Ge-169", "atom_index": atom_index + 1, "axis": AXES[axis_index],
                             "component_index": index, "target_eV_per_A": f"{target:.12g}",
                             "prediction_eV_per_A": f"{prediction:.12g}"})
    with (output_dir / "stress_unique_components.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["record_id", "tensor_term", "row_major_indices", "source_weight", "target_GPa", "prediction_GPa"], lineterminator="\n")
        writer.writeheader()
        for term, row, col, weight in TENSOR_TERMS:
            index = row * 3 + col
            writer.writerow({"record_id": "Ge-169", "tensor_term": term, "row_major_indices": f"{row},{col}",
                             "source_weight": weight, "target_GPa": f"{stress_target[index]:.12g}",
                             "prediction_GPa": f"{stress_prediction[index]:.12g}"})
    (output_dir / "source_metrics.json").write_text(json.dumps({
        "record_id": "Ge-169", "atoms": 12, "force_components": 36, "stress_entries_scored": 9,
        "stress_unique_symmetric_terms_plotted": 6, "source_evaluator_force_mae_eV_per_A": info["forces_mae_Ge"],
        "source_evaluator_stress_mae_GPa": info["stresses_mae_Ge"], "single_structure_only": True,
        "upstream_parity": False,
    }, sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    extract(args.run_dir, args.output_dir)


if __name__ == "__main__":
    main()
