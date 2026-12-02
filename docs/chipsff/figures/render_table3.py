#!/usr/bin/env python3
"""Compose the independently runnable CHIPS-FF Table 3 panels A and B."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from panel_a import draw as draw_panel_a
from panel_b import draw as draw_panel_b
from plot_common import load_data, load_plot_atlas, save_formats


def render_composite(data_path: Path, atlas_root: Path | None, output_dir: Path) -> list[Path]:
    palette, panel_label = load_plot_atlas(atlas_root)
    _, errors, time_hours = load_data(data_path)
    fig = plt.figure(figsize=(7.2, 8.6), constrained_layout=False)
    grid = fig.add_gridspec(
        1,
        3,
        width_ratios=(3.28, 1.16, 0.13),
        left=0.335,
        right=0.985,
        bottom=0.17,
        top=0.955,
        wspace=0.32,
    )
    ax_heat = fig.add_subplot(grid[0, 0])
    ax_time = fig.add_subplot(grid[0, 1], sharey=ax_heat)
    cax = fig.add_subplot(grid[0, 2])
    draw_panel_a(ax_heat, cax, errors, palette, panel_label, show_model_labels=True, letter="A")
    draw_panel_b(ax_time, time_hours, palette, panel_label, show_model_labels=False, letter="B")
    paths = save_formats(fig, output_dir, "chipsff_table3_figure1")
    plt.close(fig)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Render CHIPS-FF Table 3 Figure 1 from published table values")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "table3_published_metrics.csv")
    parser.add_argument("--atlas-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    for path in render_composite(args.data, args.atlas_root, args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
