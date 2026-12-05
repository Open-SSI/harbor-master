"""Panel A: source-reported MAEs with within-property rank color encoding."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from plot_common import FIGURE_LABELS, METRIC_COLUMNS, X_LABELS, average_ranks, load_data, load_plot_atlas, save_formats


def draw(ax, cax, errors: np.ndarray, palette: dict, panel_label, *, show_model_labels: bool = True, letter: str = "A"):
    n_models = errors.shape[0]
    ranks = np.column_stack([average_ranks(errors[:, j]) for j in range(errors.shape[1])])
    rank_fraction = (ranks - 1) / (n_models - 1)
    cmap = LinearSegmentedColormap.from_list("chipsff_relative_rank", palette["sequential"])
    mesh = ax.pcolormesh(
        np.arange(errors.shape[1] + 1),
        np.arange(n_models + 1),
        rank_fraction,
        cmap=cmap,
        vmin=0,
        vmax=1,
        edgecolors="white",
        linewidth=0.7,
        shading="flat",
    )
    ax.set_xlim(0, errors.shape[1])
    ax.set_ylim(n_models, 0)
    ax.set_xticks(np.arange(errors.shape[1]) + 0.5, X_LABELS, rotation=38, ha="right", rotation_mode="anchor")
    ax.set_xlabel("Published property MAE")
    if show_model_labels:
        ax.set_yticks(np.arange(n_models) + 0.5, FIGURE_LABELS)
    else:
        ax.set_yticks(np.arange(n_models) + 0.5, [])
        ax.tick_params(axis="y", left=False)
    ax.tick_params(axis="both", length=0, pad=4)
    for spine in ax.spines.values():
        spine.set_linewidth(1.15)

    formats = [".3f", ".3f", ".3f", ".2f", ".0f", ".0f", ".0f"]
    for row in range(n_models):
        for col in range(errors.shape[1]):
            rgb = cmap(rank_fraction[row, col])[:3]
            luminance = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
            ax.text(
                col + 0.5,
                row + 0.5,
                format(errors[row, col], formats[col]),
                ha="center",
                va="center",
                fontsize=8.9,
                color="#181818" if luminance > 0.55 else "white",
                fontweight="bold",
                zorder=3,
            )
    panel_label(ax, letter, x=-0.49 if show_model_labels else -0.12, y=1.065)

    colorbar = ax.figure.colorbar(mesh, cax=cax, ticks=[0, 0.267, 0.533, 0.8, 1])
    colorbar.ax.set_yticklabels(["1", "5", "9", "13", "16"])
    colorbar.set_label("Within-property rank\n(1 = best MAE)", labelpad=7)
    colorbar.ax.tick_params(length=2.3, pad=2)
    for spine in colorbar.ax.spines.values():
        spine.set_linewidth(0.9)
    return ax


def render_standalone(data_path: Path, atlas_root: Path, output_dir: Path) -> list[Path]:
    palette, panel_label = load_plot_atlas(atlas_root)
    _, errors, _ = load_data(data_path)
    fig = plt.figure(figsize=(6.8, 8.6))
    grid = fig.add_gridspec(1, 2, width_ratios=(3.55, 0.14), left=0.365, right=0.975, bottom=0.19, top=0.955, wspace=0.30)
    ax = fig.add_subplot(grid[0, 0])
    cax = fig.add_subplot(grid[0, 1])
    draw(ax, cax, errors, palette, panel_label)
    paths = save_formats(fig, output_dir, "chipsff_table3_panelA")
    plt.close(fig)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Render standalone CHIPS-FF Table 3 panel A")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "table3_published_metrics.csv")
    parser.add_argument("--atlas-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    for path in render_standalone(args.data, args.atlas_root, args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
