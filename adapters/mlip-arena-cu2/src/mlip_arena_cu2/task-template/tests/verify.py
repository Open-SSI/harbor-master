"""Independent verifier for the bounded Cu2 workflow variant."""

from __future__ import annotations

import argparse
import json
import math
import traceback
from pathlib import Path

import numpy as np
import torch
from ase import Atoms
from ase.io import read
from mace.calculators import MACECalculator
from scipy import stats


ENERGY_ATOL = 1e-4
FORCE_ATOL = 2e-4
GEOMETRY_ATOL = 2e-6


def predict_reference(spec: dict, model_path: Path) -> tuple[list[dict], dict]:
    """Recompute the source curve, without using the submitted trajectory."""
    torch.set_num_threads(1)
    symbol = spec["element"]
    radii = np.linspace(spec["r_min_angstrom"], spec["r_max_angstrom"], spec["npoints"])
    a = spec["cell_side_a_angstrom"]
    atoms = Atoms(
        symbol * 2,
        positions=[[a / 2 - radii[0] / 2, a / 2, a / 2], [a / 2 + radii[0] / 2, a / 2, a / 2]],
        cell=spec["cell_angstrom"],
        pbc=spec["pbc"],
    )
    atoms.calc = MACECalculator(model_paths=str(model_path), device="cpu", default_dtype="float32")
    expected = []
    for radius in radii:
        atoms.set_positions(
            [[a / 2 - radius / 2, a / 2, a / 2], [a / 2 + radius / 2, a / 2, a / 2]]
        )
        expected.append(
            {
                "radius": float(radius),
                "positions": atoms.positions.copy(),
                "cell": atoms.cell.array.copy(),
                "energy": float(atoms.get_potential_energy()),
                "forces": np.asarray(atoms.get_forces(), dtype=float).copy(),
                "numbers": atoms.numbers.copy(),
                "pbc": np.asarray(atoms.pbc, dtype=bool).copy(),
            }
        )
    atoms.calc = None
    return expected, _source_metrics(expected)


def _source_metrics(rows: list[dict]) -> dict:
    """Implement the pinned upstream analyze() formulas on curve samples."""
    rs = np.asarray([row["radius"] for row in rows], dtype=float)
    es = np.asarray([row["energy"] for row in rows], dtype=float)
    fs = np.asarray(
        [np.inner((row["positions"][1] - row["positions"][0]) / row["radius"], row["forces"][1]) for row in rows],
        dtype=float,
    )
    indices = np.argsort(rs)[::-1]
    rs, es, fs = rs[indices], es[indices], fs[indices]
    es -= es[0]
    iminf, imine = int(np.argmin(fs)), int(np.argmin(es))
    de_dr = np.gradient(es, rs)

    rounded_fs = np.copy(fs)
    rounded_fs[np.abs(rounded_fs) < 1e-2] = 0
    fs_sign = np.sign(rounded_fs)
    mask = fs_sign != 0
    force_flip = np.diff(fs_sign[mask]) != 0

    fdiff = np.diff(fs)
    fdiff_sign = np.sign(fdiff)
    mask = fdiff_sign != 0
    fdiff = fdiff[mask]
    fdiff_sign = fdiff_sign[mask]
    fdiff_flip = np.diff(fdiff_sign) != 0
    force_jump = np.abs(fdiff[:-1][fdiff_flip]).sum() + np.abs(fdiff[1:][fdiff_flip]).sum()

    ediff = np.diff(es)
    ediff[np.abs(ediff) < 1e-3] = 0
    ediff_sign = np.sign(ediff)
    mask = ediff_sign != 0
    ediff = ediff[mask]
    ediff_sign = ediff_sign[mask]
    ediff_flip = np.diff(ediff_sign) != 0
    energy_jump = np.abs(ediff[:-1][ediff_flip]).sum() + np.abs(ediff[1:][ediff_flip]).sum()

    energy_total_variation = np.sum(np.abs(np.diff(es)))
    return {
        "name": "CuCu",
        "method": "MACE-MP(M)",
        "npoints": len(rs),
        "force-flip-times": int(np.sum(force_flip)),
        "force-total-variation": float(np.sum(np.abs(np.diff(fs)))),
        "force-jump": float(force_jump),
        "energy-diff-flip-times": int(np.sum(ediff_flip)),
        "energy-grad-norm-max": float(np.max(np.abs(de_dr))),
        "energy-jump": float(energy_jump),
        "energy-total-variation": float(energy_total_variation),
        "tortuosity": float(energy_total_variation / (abs(es[0] - es.min()) + (es[-1] - es.min()))),
        "conservation-deviation": float(np.mean(np.abs(fs + de_dr))),
        "spearman-descending-force": float(stats.spearmanr(rs[iminf:], fs[iminf:]).statistic),
        "spearman-ascending-force": float(stats.spearmanr(rs[:iminf], fs[:iminf]).statistic),
        "spearman-repulsion-energy": float(stats.spearmanr(rs[imine:], es[imine:]).statistic),
        "spearman-attraction-energy": float(stats.spearmanr(rs[:imine], es[:imine]).statistic),
    }


def _fail(report_path: Path, report: dict, message: str) -> int:
    report["status"] = "fail"
    report["failures"].append(message)
    _write_report(report_path, report)
    return 1


def _json_safe(value):
    """Keep verifier diagnostics valid JSON even when an input contains NaN/Inf."""
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        if math.isnan(value):
            return "NaN"
        return "Infinity" if value > 0 else "-Infinity"
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def _write_report(report_path: Path, report: dict) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(_json_safe(report), indent=2, allow_nan=False) + "\n")


def _non_finite_paths(value, prefix="") -> list[str]:
    """Return dotted paths to non-finite numeric leaves in nested JSON data."""
    if isinstance(value, dict):
        paths = []
        for key, item in value.items():
            child = f"{prefix}.{key}" if prefix else str(key)
            paths.extend(_non_finite_paths(item, child))
        return paths
    if isinstance(value, list):
        paths = []
        for index, item in enumerate(value):
            paths.extend(_non_finite_paths(item, f"{prefix}[{index}]"))
        return paths
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if not math.isfinite(float(value)):
            return [prefix or "value"]
    return []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--submission", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = {
        "schema_version": 1,
        "status": "running",
        "estimand": "reproduction of one fixed MACE-MP(M) Cu2 curve, not MLIP Arena ranking parity",
        "tolerances": {
            "energy_eV_abs": ENERGY_ATOL,
            "force_eV_per_angstrom_abs": FORCE_ATOL,
            "geometry_angstrom_abs": GEOMETRY_ATOL,
        },
        "checks": {},
        "failures": [],
    }
    curve_path = args.submission / "CuCu.extxyz"
    metrics_path = args.submission / "metrics.json"
    if not args.submission.is_dir():
        return _fail(args.report, report, "submission directory is missing")
    if not curve_path.is_file() or not metrics_path.is_file():
        return _fail(args.report, report, "required CuCu.extxyz and/or metrics.json is missing")
    try:
        reference, expected_metrics = predict_reference(json.loads(args.spec.read_text()), args.model)
    except Exception as exc:  # preserve diagnostic details for infrastructure/debugging
        report["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        return _fail(args.report, report, "could not recompute the fixed-model reference curve")

    non_finite_reference = _non_finite_paths(expected_metrics)
    if non_finite_reference:
        report["checks"]["reference_metrics"] = {"non_finite_fields": non_finite_reference, "pass": False}
        return _fail(args.report, report, "the fixed-model reference produced non-finite source metrics")

    try:
        submitted = read(curve_path, index=":")
        submitted_metrics = json.loads(metrics_path.read_text())
    except Exception as exc:  # preserve diagnostic details for infrastructure/debugging
        report["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        return _fail(args.report, report, "could not parse the submitted curve or metrics")

    if not isinstance(submitted_metrics, dict):
        return _fail(args.report, report, "metrics.json must contain one JSON object")

    if len(submitted) != len(reference):
        return _fail(args.report, report, f"frame count mismatch: expected {len(reference)}, received {len(submitted)}")

    energy_diffs = []
    force_diffs = []
    geometry_diffs = []
    submitted_rows = []
    for i, (actual, expected) in enumerate(zip(submitted, reference, strict=True)):
        if actual.get_chemical_symbols() != ["Cu", "Cu"]:
            return _fail(args.report, report, f"frame {i} species mismatch")
        if not np.array_equal(actual.numbers, expected["numbers"]):
            return _fail(args.report, report, f"frame {i} atomic numbers mismatch")
        if not np.array_equal(np.asarray(actual.pbc, dtype=bool), expected["pbc"]):
            return _fail(args.report, report, f"frame {i} periodic boundary flags mismatch")
        try:
            positions = np.asarray(actual.positions, dtype=float)
            cell = np.asarray(actual.cell.array, dtype=float)
            energy = float(actual.get_potential_energy())
            forces = np.asarray(actual.get_forces(), dtype=float)
        except Exception as exc:
            report["exception"] = {"type": type(exc).__name__, "message": str(exc)}
            return _fail(args.report, report, f"frame {i} is missing usable geometry, energy, or forces")
        if not np.all(np.isfinite(positions)) or not np.all(np.isfinite(cell)):
            return _fail(args.report, report, f"frame {i} contains non-finite positions or cell values")
        if not math.isfinite(energy):
            return _fail(args.report, report, f"frame {i} contains a non-finite energy")
        if not np.all(np.isfinite(forces)):
            return _fail(args.report, report, f"frame {i} contains non-finite force values")
        if (
            positions.shape != expected["positions"].shape
            or cell.shape != expected["cell"].shape
            or forces.shape != expected["forces"].shape
        ):
            return _fail(args.report, report, f"frame {i} geometry/force array shape mismatch")
        radius = float(np.linalg.norm(positions[1] - positions[0]))
        geometry_diffs.append(
            max(
                float(np.max(np.abs(positions - expected["positions"]))),
                float(np.max(np.abs(cell - expected["cell"]))),
                abs(radius - expected["radius"]),
            )
        )
        energy_diffs.append(abs(energy - expected["energy"]))
        force_diffs.append(float(np.max(np.abs(forces - expected["forces"]))))
        submitted_rows.append({"radius": radius, "positions": positions, "forces": forces, "energy": energy})

    report["checks"]["frame_count"] = {"expected": len(reference), "actual": len(submitted), "pass": True}
    report["checks"]["geometry"] = {"max_abs_error_angstrom": max(geometry_diffs), "pass": max(geometry_diffs) <= GEOMETRY_ATOL}
    report["checks"]["energy"] = {"max_abs_error_eV": max(energy_diffs), "pass": max(energy_diffs) <= ENERGY_ATOL}
    report["checks"]["forces"] = {"max_abs_error_eV_per_angstrom": max(force_diffs), "pass": max(force_diffs) <= FORCE_ATOL}

    if not report["checks"]["geometry"]["pass"]:
        report["failures"].append("geometry does not reproduce the source distance grid/cell")
    if not report["checks"]["energy"]["pass"]:
        report["failures"].append("one or more energies differ from the pinned model reference")
    if not report["checks"]["forces"]["pass"]:
        report["failures"].append("one or more force components differ from the pinned model reference")

    calculated_metrics = _source_metrics(submitted_rows)
    non_finite_calculated = _non_finite_paths(calculated_metrics)
    if non_finite_calculated:
        report["checks"]["source_metrics"] = {"non_finite_fields": non_finite_calculated, "pass": False}
        return _fail(args.report, report, "submitted curve produced non-finite source metrics")
    metric_keys = set(expected_metrics)
    if set(submitted_metrics) != metric_keys:
        report["failures"].append("metrics.json fields do not match the declared source analyzer output")
    metric_errors = {}
    for key in sorted(metric_keys & set(submitted_metrics)):
        expected = calculated_metrics[key]
        actual = submitted_metrics[key]
        if isinstance(expected, str):
            equal = actual == expected
            error = 0.0 if equal else None
        elif isinstance(expected, int):
            equal = isinstance(actual, int) and not isinstance(actual, bool) and actual == expected
            error = 0.0 if equal else None
        else:
            if not isinstance(actual, (int, float)) or isinstance(actual, bool) or not math.isfinite(float(actual)):
                error, equal = None, False
            else:
                error = abs(float(actual) - float(expected))
                equal = error <= max(1e-6, 1e-6 * abs(float(expected)))
        metric_errors[key] = {"abs_error": error, "pass": equal}
        if expected is not None and isinstance(expected, (float, int)) and not isinstance(expected, bool) and (
            not isinstance(actual, (int, float)) or isinstance(actual, bool) or not math.isfinite(float(actual))
        ):
            metric_errors[key]["reason"] = "expected a finite JSON number"
        if not equal:
            failure = (
                f"source metric is non-finite or not numeric: {key}"
                if "reason" in metric_errors[key]
                else f"source metric mismatch: {key}"
            )
            report["failures"].append(failure)
    report["checks"]["source_metrics"] = {
        "fields": metric_errors,
        "match_recomputed_submission": all(item["pass"] for item in metric_errors.values()) and set(submitted_metrics) == metric_keys,
        "expected_reference_metrics": expected_metrics,
    }

    if report["failures"]:
        report["status"] = "fail"
        status = 1
    else:
        report["status"] = "pass"
        status = 0
    _write_report(args.report, report)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
