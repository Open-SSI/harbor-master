#!/usr/bin/env python3
"""Check source-format CHIPS-FF outputs against the hidden pinned MACE result."""

import csv
import json
import math
import os
import sys
import zipfile
from pathlib import Path


class InvalidSubmission(Exception):
    pass


FORCE_ZIP = "AI-MLFF-forces-mlearn_Ge-test-multimae.csv.zip"
STRESS_ZIP = "AI-MLFF-stresses-mlearn_Ge-test-multimae.csv.zip"
JOB_INFO = "mlearn_mace_job_info.json"


def _numbers(value, label):
    try:
        numbers = [float(item) for item in value.split(";")]
    except (AttributeError, ValueError) as exc:
        raise InvalidSubmission(f"{label} is not a semicolon-separated numeric vector") from exc
    if not numbers or not all(math.isfinite(item) for item in numbers):
        raise InvalidSubmission(f"{label} is empty or contains a non-finite value")
    return numbers


def _one_csv(archive_path, expected_csv):
    if not archive_path.is_file():
        raise InvalidSubmission(f"Missing required output: {archive_path.name}")
    try:
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            if names != [expected_csv]:
                raise InvalidSubmission(f"{archive_path.name} must contain only {expected_csv}")
            with archive.open(expected_csv) as stream:
                rows = list(csv.DictReader(line.decode("utf-8") for line in stream))
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError) as exc:
        raise InvalidSubmission(f"Cannot read {archive_path.name}: {exc}") from exc
    if len(rows) != 1 or set(rows[0]) != {"id", "target", "prediction"}:
        raise InvalidSubmission(f"{archive_path.name} must have one id/target/prediction row")
    if rows[0]["id"] != "Ge-169":
        raise InvalidSubmission(f"{archive_path.name} row ID must be Ge-169")
    return rows[0]


def _load_record(dataset_zip):
    try:
        with zipfile.ZipFile(dataset_zip) as archive:
            if archive.namelist() != ["mlearn.json"]:
                raise InvalidSubmission("Solver-visible input archive must contain only mlearn.json")
            records = json.loads(archive.read("mlearn.json"))
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InvalidSubmission(f"Cannot read solver-visible MLearn input: {exc}") from exc
    if not isinstance(records, list) or len(records) != 1 or records[0].get("jid") != "Ge-169":
        raise InvalidSubmission("Solver-visible input must contain exactly the Ge-169 record")
    return records[0]


def _assert_close(actual, expected, abs_tol, rel_tol=0.0, label="vector"):
    if len(actual) != len(expected):
        raise InvalidSubmission(f"{label} length is {len(actual)}; expected {len(expected)}")
    for index, (got, want) in enumerate(zip(actual, expected)):
        if abs(got - want) > abs_tol + rel_tol * abs(want):
            raise InvalidSubmission(f"{label}[{index}] differs from pinned reference: {got} vs {want}")


def _mae(actual, target):
    return sum(abs(a - b) for a, b in zip(actual, target)) / len(target)


def evaluate(artifact_dir, reference_path, dataset_zip):
    artifact_dir = Path(artifact_dir)
    reference = json.loads(Path(reference_path).read_text())
    record = _load_record(Path(dataset_zip))
    force_row = _one_csv(artifact_dir / FORCE_ZIP, FORCE_ZIP.removesuffix(".zip"))
    stress_row = _one_csv(artifact_dir / STRESS_ZIP, STRESS_ZIP.removesuffix(".zip"))

    target_forces = [float(value) for vector in record["forces"] for value in vector]
    raw_stresses = record["stresses"]
    target_stresses = [float(value) * 0.1 for vector in raw_stresses for value in vector]
    submitted_force_target = _numbers(force_row["target"], "force target")
    submitted_force_prediction = _numbers(force_row["prediction"], "force prediction")
    submitted_stress_target = _numbers(stress_row["target"], "stress target")
    submitted_stress_prediction = _numbers(stress_row["prediction"], "stress prediction")

    if len(target_forces) != 36 or len(target_stresses) != 9:
        raise InvalidSubmission("Pinned Ge-169 structure must yield 36 force and 9 stress components")
    _assert_close(submitted_force_target, target_forces, 1e-12, label="force target")
    _assert_close(submitted_stress_target, target_stresses, 1e-12, label="stress target")
    force_reference = [float(value) for vector in reference["forces_prediction_eV_per_A"] for value in vector]
    stress_reference = [float(value) for value in reference["stress_prediction_gpa_flat_row_major"]]
    tolerances = reference["comparison_tolerance"]
    _assert_close(
        submitted_force_prediction,
        force_reference,
        float(tolerances["forces_absolute"]),
        float(tolerances["forces_relative"]),
        "force prediction",
    )
    _assert_close(
        submitted_stress_prediction,
        stress_reference,
        float(tolerances["stress_absolute_GPa"]),
        label="stress prediction",
    )

    force_mae = _mae(submitted_force_prediction, submitted_force_target)
    stress_mae = _mae(submitted_stress_prediction, submitted_stress_target)
    metric_tol = float(tolerances["metric_absolute"])
    if abs(force_mae - float(reference["source_metrics"]["forces_mae_eV_per_A"])) > metric_tol:
        raise InvalidSubmission("Recomputed force MAE differs from the pinned source metric")
    if abs(stress_mae - float(reference["source_metrics"]["stress_mae_GPa"])) > metric_tol:
        raise InvalidSubmission("Recomputed stress MAE differs from the pinned source metric")

    info_path = artifact_dir / JOB_INFO
    if not info_path.is_file():
        raise InvalidSubmission(f"Missing required output: {JOB_INFO}")
    try:
        info = json.loads(info_path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidSubmission(f"Cannot read {JOB_INFO}: {exc}") from exc
    if info.get("calculator_type") != "mace" or info.get("mlearn_elements") != ["Ge"]:
        raise InvalidSubmission("Job info must identify the MACE Ge workflow")
    if abs(float(info.get("forces_mae_Ge", float("nan"))) - force_mae) > metric_tol:
        raise InvalidSubmission("Job-info force MAE does not match the submitted force vectors")
    if abs(float(info.get("stresses_mae_Ge", float("nan"))) - stress_mae) > metric_tol:
        raise InvalidSubmission("Job-info stress MAE does not match the submitted stress vectors")

    return {
        "status": "pass",
        "record_id": "Ge-169",
        "atoms": 12,
        "force_components": 36,
        "stress_components": 9,
        "force_mae_eV_per_A": force_mae,
        "stress_mae_GPa": stress_mae,
        "single_structure_only": True,
        "source_parity": False,
    }


def main():
    reward_file = Path("/logs/verifier/reward.txt")
    status_file = Path("/logs/verifier/evaluation.json")
    reward_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = evaluate(
            os.environ.get("CHIPSFF_ARTIFACT_DIR", "/app/artifacts"),
            os.environ.get("CHIPSFF_REFERENCE", "/tests/reference_predictions.json"),
            os.environ.get("CHIPSFF_DATASET", "/app/data/mlearn.json.zip"),
        )
    except InvalidSubmission as exc:
        result = {"status": "fail", "failure_class": "invalid_or_incomplete_submission", "reason": str(exc)}
    except Exception as exc:
        result = {"status": "verifier_error", "failure_class": "harness", "reason": f"{type(exc).__name__}: {exc}"}
        reward_file.write_text("0\n")
        status_file.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
        raise
    reward_file.write_text("1\n" if result["status"] == "pass" else "0\n")
    status_file.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
