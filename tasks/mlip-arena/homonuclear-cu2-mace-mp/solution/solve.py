"""Reference solver implementing the source diatomics curve operation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from ase import Atoms
from ase.calculators.calculator import Calculator
from ase.io import read, write
from mace.calculators import MACECalculator
from scipy import stats


def source_metrics(curve_path: Path, method: str) -> dict:
    """Port the source analyzer's curve metrics for one element pair."""
    trajectory = read(curve_path, index=":")
    rs, es, fs = [], [], []
    for atoms in trajectory:
        vec = atoms.positions[1] - atoms.positions[0]
        radius = np.linalg.norm(vec)
        rs.append(radius)
        es.append(atoms.get_potential_energy())
        fs.append(np.inner(vec / radius, atoms.get_forces()[1]))

    rs = np.asarray(rs)
    es = np.asarray(es)
    fs = np.asarray(fs)
    indices = np.argsort(rs)[::-1]
    rs, es, fs = rs[indices], es[indices], fs[indices]
    eshift = es[0]
    es = es - eshift

    iminf = np.argmin(fs)
    imine = np.argmin(es)
    de_dr = np.gradient(es, rs)

    rounded_fs = np.copy(fs)
    rounded_fs[np.abs(rounded_fs) < 1e-2] = 0
    fs_sign = np.sign(rounded_fs)
    mask = fs_sign != 0
    fs_sign = fs_sign[mask]
    force_flip = np.diff(fs_sign) != 0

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
    metrics = {
        "name": "CuCu",
        "method": method,
        "npoints": int(len(rs)),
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
    return metrics


def calculate(spec: dict, model_path: Path, output_dir: Path) -> dict:
    torch.set_num_threads(1)
    symbol = spec["element"]
    r_values = np.linspace(spec["r_min_angstrom"], spec["r_max_angstrom"], spec["npoints"])
    a = spec["cell_side_a_angstrom"]
    cell = spec["cell_angstrom"]
    atoms = Atoms(
        symbol * 2,
        positions=[[a / 2 - r_values[0] / 2, a / 2, a / 2], [a / 2 + r_values[0] / 2, a / 2, a / 2]],
        cell=cell,
        pbc=spec["pbc"],
    )
    atoms.calc = MACECalculator(model_paths=str(model_path), device="cpu", default_dtype="float32")
    output_dir.mkdir(parents=True, exist_ok=True)
    trajectory = output_dir / "CuCu.extxyz"
    if trajectory.exists():
        trajectory.unlink()
    for radius in r_values:
        atoms.set_positions(
            [[a / 2 - radius / 2, a / 2, a / 2], [a / 2 + radius / 2, a / 2, a / 2]]
        )
        atoms.get_potential_energy()
        write(trajectory, atoms, append=True)
    atoms.calc = None
    metrics = source_metrics(trajectory, "MACE-MP(M)")
    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=Path("/opt/mlip-arena/model.model"))
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    calculate(spec, args.model, args.output)


if __name__ == "__main__":
    main()
