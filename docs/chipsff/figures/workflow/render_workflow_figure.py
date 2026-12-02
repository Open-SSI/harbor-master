#!/usr/bin/env python3
"""Render standalone force/stress panels and their two-panel composition.

Set PLOT_ATLAS_ROOT (or pass --plot-atlas-root) to the local Plot Atlas checkout.
The force parity panel is custom because Plot Atlas' registered joint_scatter
recipe models association and marginal distributions, and its catalog warns
against using that grammar when prediction is the main question. The paired
stress panel uses the registered paired_dumbbell primitive.
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_DATA = HERE / "data"
DEFAULT_OUTPUT = HERE


def atlas_root_from_args(value):
    root = value or os.environ.get("PLOT_ATLAS_ROOT")
    if not root:
        raise SystemExit("Set PLOT_ATLAS_ROOT or pass --plot-atlas-root to the Plot Atlas checkout.")
    root = Path(root).expanduser().resolve()
    if not (root / "src" / "plot_atlas" / "__init__.py").is_file():
        raise SystemExit(f"PLOT_ATLAS_ROOT does not contain src/plot_atlas: {root}")
    sys.path.insert(0, str(root / "src"))
    return root


def read_rows(path):
    with Path(path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def style_axes(ax, tick_font=10.5):
    import matplotlib.ticker as mticker

    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.3)
        spine.set_color("#272727")
    ax.tick_params(axis="both", which="major", width=1.15, length=4.2, direction="out", color="#272727")
    for label in (*ax.get_xticklabels(), *ax.get_yticklabels()):
        label.set_fontsize(tick_font)
        label.set_fontweight("bold")
    ax.xaxis.label.set_size(11.5)
    ax.yaxis.label.set_size(11.5)
    ax.xaxis.label.set_fontweight("normal")
    ax.yaxis.label.set_fontweight("normal")


def draw_force(ax, rows, metrics, atlas):
    import numpy as np
    from matplotlib.ticker import MultipleLocator
    from plot_atlas import get_palette, panel_label

    palette = get_palette("isotope_sites")
    colors = {"x": palette["categorical"][0], "y": palette["categorical"][1], "z": palette["categorical"][2]}
    markers = {"x": "o", "y": "s", "z": "^"}
    for axis in ("x", "y", "z"):
        subset = [row for row in rows if row["axis"] == axis]
        target = np.asarray([float(row["target_eV_per_A"]) for row in subset])
        prediction = np.asarray([float(row["prediction_eV_per_A"]) for row in subset])
        ax.scatter(target, prediction, s=50, marker=markers[axis], color=colors[axis],
                   edgecolor="white", linewidth=0.65, alpha=0.9, label=f"{axis}-component (n=12)", zorder=3)

    lo, hi = -0.35, 0.35
    ax.plot([lo, hi], [lo, hi], color="#3A3A3A", linestyle=(0, (4, 3)), linewidth=1.45,
            label="1:1 reference", zorder=2)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal", adjustable="box")
    ax.xaxis.set_major_locator(MultipleLocator(0.1))
    ax.yaxis.set_major_locator(MultipleLocator(0.1))
    ax.set_xlabel("DFT force component (eV Å$^{-1}$)")
    ax.set_ylabel("MACE force component (eV Å$^{-1}$)")
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#9A9A9A",
              framealpha=0.96, fontsize=10.5, handlelength=1.6, borderpad=0.45, labelspacing=0.3)
    for text in ax.get_legend().get_texts():
        text.set_fontweight("normal")
        text.set_fontsize(10.5)
    ax.text(0.97, 0.035,
            f"MAE = {metrics['source_evaluator_force_mae_eV_per_A']:.6f} eV Å$^{{-1}}$\n36 components · one 12-atom structure",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=9.6,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "edgecolor": "#C8C8C8", "linewidth": 0.65}, zorder=5)
    panel_label(ax, "A", x=-0.15, y=1.06)
    style_axes(ax)


def draw_stress(ax, rows, metrics, atlas):
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MultipleLocator
    from plot_atlas import get_palette, paired_dumbbell, panel_label

    palette = get_palette("paired_teal_orange")
    categories = [row["tensor_term"] for row in rows]
    target = [float(row["target_GPa"]) for row in rows]
    prediction = [float(row["prediction_GPa"]) for row in rows]
    endpoint_labels = ["+0.00" if abs(value) < 0.005 else f"{value:+.2f}" for value in prediction]
    paired_dumbbell(
        ax, categories, target, prediction, palette,
        end_labels=endpoint_labels,
        xlabel="Stress tensor component (GPa)", xlim=(-0.72, 2.05),
        gradient=True, marker_size=120,
    )
    # Keep endpoint values near their markers rather than above the connecting
    # lines; this avoids clipping the first row and the MAE annotation.
    y_positions = list(range(len(categories) - 1, -1, -1))
    for label, value, y in zip(ax.texts[:len(categories)], prediction, y_positions):
        label.set_position((value + (0.045 if value >= 0 else -0.045), y + 0.12))
        label.set_horizontalalignment("left" if value >= 0 else "right")
        label.set_verticalalignment("bottom")
        label.set_fontsize(9.2)
    ax.grid(False)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    handles = [
        Line2D([], [], marker="o", linestyle="none", markersize=8, color=palette["start"], label="DFT reference"),
        Line2D([], [], marker="o", linestyle="none", markersize=8, color=palette["end"], label="MACE prediction"),
    ]
    legend = ax.legend(handles=handles, loc="lower right", frameon=True, facecolor="white", edgecolor="#9A9A9A",
                       framealpha=0.96, fontsize=10.5, borderpad=0.45, labelspacing=0.35)
    for text in legend.get_texts():
        text.set_fontsize(10.5)
    ax.text(0.02, 0.98,
            f"MAE = {metrics['source_evaluator_stress_mae_GPa']:.6f} GPa\n9 scored entries · 6 symmetry-unique terms",
            transform=ax.transAxes, ha="left", va="top", fontsize=9.4,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "edgecolor": "#C8C8C8", "linewidth": 0.65}, zorder=6)
    ax.text(0.02, -0.20, "Three off-diagonal terms each contribute twice in the source 3×3 flattening.",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.8, color="#353535")
    panel_label(ax, "B", x=-0.15, y=1.06)
    style_axes(ax)


def save(fig, path, dpi=300):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = {"Creator": "CHIPS-FF Harbor workflow adaptation; Plot Atlas local render", "CreationDate": None, "ModDate": None}
    fig.savefig(path.with_suffix(".png"), dpi=dpi, bbox_inches="tight", pad_inches=0.08, metadata={"Software": "Matplotlib; Plot Atlas"})
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.08, metadata=metadata)
    fig.savefig(path.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.08, metadata={"Date": None})
    svg_path = path.with_suffix(".svg")
    svg_text = svg_path.read_text(encoding="utf-8")
    svg_path.write_text("\n".join(line.rstrip() for line in svg_text.splitlines()) + "\n", encoding="utf-8")


def render(data_dir, output_dir, which, atlas):
    import matplotlib as mpl
    import matplotlib.pyplot as plt
    from plot_atlas import apply_publication_style

    force_rows = read_rows(Path(data_dir) / "force_components.csv")
    stress_rows = read_rows(Path(data_dir) / "stress_unique_components.csv")
    metrics = json.loads((Path(data_dir) / "source_metrics.json").read_text())
    apply_publication_style(font_size=10.5)
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "axes.labelsize": 11.5, "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
        "legend.fontsize": 10.5, "axes.grid": False, "pdf.fonttype": 42, "svg.fonttype": "none",
    })
    output_dir = Path(output_dir)
    if which in ("force", "both"):
        fig, ax = plt.subplots(figsize=(5.15, 4.65), constrained_layout=False)
        draw_force(ax, force_rows, metrics, atlas)
        fig.subplots_adjust(left=0.17, right=0.98, bottom=0.17, top=0.95)
        save(fig, output_dir / "workflow_force_panel")
        plt.close(fig)
    if which in ("stress", "both"):
        fig, ax = plt.subplots(figsize=(6.05, 4.65), constrained_layout=False)
        draw_stress(ax, stress_rows, metrics, atlas)
        fig.subplots_adjust(left=0.26, right=0.98, bottom=0.26, top=0.95)
        save(fig, output_dir / "workflow_stress_panel")
        plt.close(fig)
    if which == "both":
        fig, axes = plt.subplots(1, 2, figsize=(11.25, 4.9), gridspec_kw={"width_ratios": [1.0, 1.24]}, constrained_layout=False)
        draw_force(axes[0], force_rows, metrics, atlas)
        draw_stress(axes[1], stress_rows, metrics, atlas)
        fig.subplots_adjust(left=0.085, right=0.985, bottom=0.235, top=0.94, wspace=0.35)
        save(fig, output_dir / "chipsff_ge169_workflow_figure")
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plot-atlas-root", type=Path)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--panel", choices=("force", "stress", "both"), default="both")
    args = parser.parse_args()
    atlas = atlas_root_from_args(str(args.plot_atlas_root) if args.plot_atlas_root else None)
    render(args.data_dir, args.output_dir, args.panel, atlas)


if __name__ == "__main__":
    main()
