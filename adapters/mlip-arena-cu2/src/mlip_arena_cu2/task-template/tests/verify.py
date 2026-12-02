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
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return 1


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
        submitted = read(curve_path, index=":")
        submitted_metrics = json.loads(metrics_path.read_text())
    except Exception as exc:  # preserve diagnostic details for infrastructure/debugging
        report["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        return _fail(args.report, report, "could not parse or recompute the submitted curve")

    if len(submitted) != len(reference):
        return _fail(args.report, report, f"frame count mismatch: expected {len(reference)}, received {len(submitted)}")

    energy_diffs = []
    force_diffs = []
    geometry_diffs = []
    for i, (actual, expected) in enumerate(zip(submitted, reference, strict=True)):
        if actual.get_chemical_symbols() != ["Cu", "Cu"]:
            return _fail(args.report, report, f"frame {i} species mismatch")
        if not np.array_equal(actual.numbers, expected["numbers"]):
            return _fail(args.report, report, f"frame {i} atomic numbers mismatch")
        if not np.array_equal(np.asarray(actual.pbc, dtype=bool), expected["pbc"]):
            return _fail(args.report, report, f"frame {i} periodic boundary flags mismatch")
        geometry_diffs.append(
            max(
                float(np.max(np.abs(actual.positions - expected["positions"]))),
                float(np.max(np.abs(actual.cell.array - expected["cell"]))),
                abs(float(np.linalg.norm(actual.positions[1] - actual.positions[0])) - expected["radius"]),
            )
        )
        energy_diffs.append(abs(float(actual.get_potential_energy()) - expected["energy"]))
        force_diffs.append(float(np.max(np.abs(np.asarray(actual.get_forces(), dtype=float) - expected["forces"]))))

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

    calculated_metrics = _source_metrics(
        [
            {
                "radius": float(np.linalg.norm(frame.positions[1] - frame.positions[0])),
                "positions": frame.positions,
                "forces": frame.get_forces(),
                "energy": frame.get_potential_energy(),
            }
            for frame in submitted
        ]
    )
    metric_keys = set(expected_metrics)
    if set(submitted_metrics) != metric_keys:
        report["failures"].append("metrics.json fields do not match the declared source analyzer output")
    metric_errors = {}
    for key in sorted(metric_keys & set(submitted_metrics)):
        expected = calculated_metrics[key]
        actual = submitted_metrics[key]
        if isinstance(expected, (int, str)):
            equal = actual == expected
            error = 0.0 if equal else None
        else:
            try:
                error = abs(float(actual) - float(expected))
                equal = math.isfinite(float(actual)) and error <= max(1e-6, 1e-6 * abs(float(expected)))
            except (TypeError, ValueError):
                error, equal = None, False
        metric_errors[key] = {"abs_error": error, "pass": equal}
        if not equal:
            report["failures"].append(f"source metric mismatch: {key}")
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
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
