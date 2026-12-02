"""Render the derived Cu2 MACE curve using the Plot Atlas timecourse grammar."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.font_manager import FontProperties
from matplotlib.ticker import MaxNLocator

from plot_atlas import timecourse


HERE = Path(__file__).resolve().parent
ATLAS_PALETTE = "nature_steered_dynamics / ml_global"
ATLAS_BLUE = "#337FB0"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_curve(path: Path) -> dict[str, np.ndarray]:
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 618:
        raise ValueError(f"expected 618 checked-in source-workflow points, got {len(rows)}")
    values = {
        key: np.asarray([float(row[key]) for row in rows], dtype=float)
        for key in rows[0]
    }
    if not all(np.isfinite(array).all() for array in values.values()):
        raise ValueError("curve contains non-finite values")
    if not np.all(np.diff(values["distance_angstrom"]) > 0):
        raise ValueError("distance grid must be strictly increasing")
    return values


def configure_axes(ax) -> None:
    # The Atlas timecourse primitive owns the ordered-series grammar. Apply the
    # repository's publication typography and heavier-spine override after it.
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.15)
        spine.set_color("#222222")
    ax.tick_params(axis="both", which="major", width=1.1, length=4.0,
                   color="#222222", labelsize=10.5, direction="out")
    for label in (*ax.get_xticklabels(), *ax.get_yticklabels()):
        label.set_fontweight("bold")
        label.set_fontfamily("Arial")
    ax.xaxis.label.set_fontproperties(FontProperties(family="Arial", size=11.5))
    ax.yaxis.label.set_fontproperties(FontProperties(family="Arial", size=11.5))
    ax.xaxis.set_major_locator(MaxNLocator(6))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.grid(False)


def render(csv_path: Path, output_dir: Path) -> dict:
    curve = load_curve(csv_path)
    x = curve["distance_angstrom"]
    energy = curve["energy_eV"]
    radial_force = curve["radial_force_eV_per_angstrom"]

    output_dir.mkdir(parents=True, exist_ok=True)
    font_manager.findfont("Arial", fallback_to_default=True)
    plt.rcParams.update({
        "font.family": "Arial",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 10.5,
        "axes.labelsize": 11.5,
        "axes.linewidth": 1.15,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
    })
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 6.2), sharex=True,
                             gridspec_kw={"height_ratios": [1, 1], "hspace": 0.12})

    timecourse(axes[0], x, [energy], ["MACE-MP(M), Cu₂"], [ATLAS_BLUE],
               ylabel="Potential energy [eV]", xlabel=None, markers=False,
               legend=False, line_width=1.8)
    timecourse(axes[1], x, [radial_force], ["MACE-MP(M), Cu₂"], [ATLAS_BLUE],
               ylabel="Radial force on atom 2 [eV/Å]",
               xlabel="Cu–Cu distance [Å]", markers=False,
               legend=False, line_width=1.8)
    for ax in axes:
        configure_axes(ax)
        ax.set_xlim(float(x.min()), float(x.max()))
        ax.margins(x=0.01, y=0.10)
    # Direction convention: positive values point atom 2 away from atom 1.
    axes[1].axhline(0, color="#777777", linewidth=0.8, zorder=0)

    for letter, ax in zip(("A", "B"), axes):
        ax.text(-0.115, 0.985, letter, transform=ax.transAxes,
                ha="left", va="top", fontsize=12.5, fontweight="bold",
                fontfamily="Arial", clip_on=False)

    fig.subplots_adjust(left=0.155, right=0.985, top=0.975, bottom=0.12)
    png = output_dir / "cu2-mace-curve.png"
    pdf = output_dir / "cu2-mace-curve.pdf"
    fig.savefig(png, dpi=300, facecolor="white")
    fig.savefig(pdf, facecolor="white", metadata={
        "Title": "Single-model MACE-MP(M) Cu2 derived workflow curve",
        "Subject": "Derived Harbor workflow task; not MLIP Arena leaderboard parity",
        "Creator": "Harbor-Master MLIP Arena adapter evidence",
        "CreationDate": None,
        "ModDate": None,
    })
    plt.close(fig)

    versions = {}
    for module in ("matplotlib", "numpy", "scipy", "Pillow"):
        try:
            imported = __import__(module)
            versions[module] = getattr(imported, "__version__", "unknown")
        except ImportError:
            versions[module] = None
    try:
        import PIL
        versions["Pillow"] = PIL.__version__
    except ImportError:
        versions["Pillow"] = None
    try:
        system_version = subprocess.run(["sw_vers", "-productVersion"], check=True,
                                       capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        system_version = platform.platform()
    fingerprint = {
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "platform": platform.platform(),
        "macos_version": system_version,
        "backend": matplotlib.get_backend(),
        "packages": versions,
        "font": "Arial (macOS Supplemental Arial.ttf; fallback Liberation Sans, DejaVu Sans)",
        "atlas_checkout": "/Users/yicao/.codex/.chatgpt-projects/g-p-6aa88e35293481918a7b8159df39d546/plot_library",
        "atlas_panel": "timecourse",
        "atlas_palette_role": ATLAS_PALETTE,
    }
    record = {
        "schema_version": 1,
        "data": str(csv_path),
        "data_sha256": sha256(csv_path),
        "render_environment": fingerprint,
        "render_artifacts": {
            p.suffix[1:]: {"path": p.name, "sha256": sha256(p), "bytes": p.stat().st_size}
            for p in (png, pdf)
        },
        "render_settings": {
            "canvas_inches": [8.5, 6.2],
            "png_dpi": 300,
            "markers": False,
            "uncertainty_band": False,
            "panel_letters_pt": 12.5,
            "axis_titles_pt": 11.5,
            "tick_and_legend_pt": 10.5,
            "spine_width_pt": 1.15,
            "decorative_grid": False,
        },
    }
    (output_dir / "render-environment.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=HERE / "curve.csv")
    parser.add_argument("--output-dir", type=Path,
                        default=HERE / "figures")
    args = parser.parse_args()
    print(json.dumps(render(args.csv, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
