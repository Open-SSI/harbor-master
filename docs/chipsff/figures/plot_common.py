"""Shared source-data and Plot Atlas setup for the one-off CHIPS-FF panels."""

from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
METRIC_COLUMNS = [
    "mae_a_A",
    "mae_b_A",
    "mae_c_A",
    "mae_volume_A3",
    "mae_bulk_modulus_GPa",
    "mae_C11_GPa",
    "mae_C44_GPa",
]
X_LABELS = [r"$a$ (Å)", r"$b$ (Å)", r"$c$ (Å)", r"$V$ (Å$^3$)", r"$K_v$ (GPa)", r"$C_{11}$ (GPa)", r"$C_{44}$ (GPa)"]
FIGURE_LABELS = [
    "ALIGNN-FF",
    "CHGNet",
    "eqV2-153M OMat",
    "eqV2-31M OMat",
    "eqV2-31M OMat+MPTrj+sAlex",
    "eqV2-86M OMat",
    "eqV2-86M OMat+MPTrj+sAlex",
    "MACE-MP-0",
    "MACE-Alexandria",
    "MACE-MPA-0",
    "MatGL-M3GNet",
    "MatGL-direct",
    "MatterSim",
    "ORB-d3-v2",
    "ORB-v2",
    "SevenNet-0",
]


def load_plot_atlas(atlas_root: Path | None = None):
    if atlas_root is None and not os.environ.get("PLOT_ATLAS_ROOT"):
        raise FileNotFoundError("Set PLOT_ATLAS_ROOT or pass --atlas-root to the user's Plot Atlas repository.")
    root = atlas_root or Path(os.environ["PLOT_ATLAS_ROOT"])
    source = root / "src"
    if not source.is_dir():
        raise FileNotFoundError(f"Plot Atlas source directory does not exist: {source}")
    if str(source) not in sys.path:
        sys.path.insert(0, str(source))
    from plot_atlas import apply_publication_style, get_palette, panel_label

    apply_publication_style(10.5)
    return get_palette("descriptor_reduction"), panel_label


def load_data(path: Path | None = None) -> tuple[list[str], np.ndarray, np.ndarray]:
    source = path or HERE / "table3_published_metrics.csv"
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 16:
        raise ValueError(f"expected 16 published models, found {len(rows)}")
    labels = [row["model"] for row in rows]
    errors = np.array([[float(row[column]) for column in METRIC_COLUMNS] for row in rows])
    time_hours = np.array([float(row["cpu_time_s"]) / 3600 for row in rows])
    if not np.isfinite(errors).all() or not np.isfinite(time_hours).all():
        raise ValueError("source table contains non-finite values")
    return labels, errors, time_hours


def average_ranks(values: np.ndarray) -> np.ndarray:
    """Ascending average ranks with 1 as the smallest/best error."""
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values), dtype=float)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        ranks[order[i:j]] = (i + 1 + j) / 2
        i = j
    return ranks


def save_formats(fig, output_dir: Path, stem: str) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in (".png", ".pdf", ".svg"):
        path = output_dir / f"{stem}{suffix}"
        if suffix == ".pdf":
            fig.savefig(path, dpi=600, bbox_inches="tight", metadata={"CreationDate": None, "ModDate": None})
        elif suffix == ".svg":
            fig.savefig(path, dpi=600, bbox_inches="tight", metadata={"Date": None})
            svg_lines = path.read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join(line.rstrip() for line in svg_lines) + "\n", encoding="utf-8")
        else:
            fig.savefig(path, dpi=600, bbox_inches="tight")
        written.append(path)
    return written
