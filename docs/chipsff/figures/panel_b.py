"""Panel B: source-reported per-CPU compute time, plotted on a log axis."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from plot_common import FIGURE_LABELS, load_data, load_plot_atlas, save_formats


def draw(ax, time_hours: np.ndarray, palette: dict, panel_label, *, show_model_labels: bool = False, letter: str = "B"):
    n_models = len(time_hours)
    y = np.arange(n_models) + 0.5
    ax.barh(y, time_hours - 2, left=2, height=0.64, color=palette["total"], edgecolor=palette["ink"], linewidth=0.55)
    ax.set_xscale("log")
    ax.set_xlim(2, 120)
    ax.set_ylim(n_models, 0)
    ax.set_xticks([3, 10, 30, 100], ["3", "10", "30", "100"])
    ax.set_xlabel("CPU time per CPU (h; log)")
    ax.tick_params(axis="x", length=3, pad=3)
    if show_model_labels:
        ax.set_yticks(y, FIGURE_LABELS)
        ax.tick_params(axis="y", length=0, pad=4)
    else:
        # Do not replace the shared locator/formatter: the composite's Panel A
        # owns the model labels on this shared y axis.
        ax.tick_params(axis="y", left=False, labelleft=False)
        ax.spines["left"].set_visible(False)
    for spine in ax.spines.values():
        spine.set_linewidth(1.15)
    panel_label(ax, letter, x=-0.09 if show_model_labels else -0.08, y=1.065)
    return ax


def render_standalone(data_path: Path, atlas_root: Path, output_dir: Path) -> list[Path]:
    palette, panel_label = load_plot_atlas(atlas_root)
    _, _, time_hours = load_data(data_path)
    fig, ax = plt.subplots(figsize=(5.6, 8.6))
    fig.subplots_adjust(left=0.49, right=0.96, bottom=0.13, top=0.955)
    draw(ax, time_hours, palette, panel_label, show_model_labels=True)
    paths = save_formats(fig, output_dir, "chipsff_table3_panelB")
    plt.close(fig)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Render standalone CHIPS-FF Table 3 panel B")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "table3_published_metrics.csv")
    parser.add_argument("--atlas-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    for path in render_standalone(args.data, args.atlas_root, args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
