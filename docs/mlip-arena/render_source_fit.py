#!/usr/bin/env python3
"""Render a source-derived MLIP Arena / Harbor fit schematic."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle


INK = "#243247"
BLUE = "#3C6E9B"
BLUE_PALE = "#EAF2F8"
TEAL = "#2C7A78"
TEAL_PALE = "#E8F4F2"
AMBER = "#B56B1F"
AMBER_PALE = "#FBF1E3"
ROSE = "#A74747"
ROSE_PALE = "#F9EAEA"
MUTED = "#5D6876"
LINE = "#AAB5C1"
WHITE = "#FFFFFF"


def rounded_box(ax, x: float, y: float, w: float, h: float, face: str, edge: str = LINE, lw: float = 0.9) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.006,rounding_size=0.012",
            facecolor=face,
            edgecolor=edge,
            linewidth=lw,
            transform=ax.transAxes,
            clip_on=False,
        )
    )


def label(ax, x: float, y: float, text: str, *, size: float, color: str = INK, weight: str = "normal") -> None:
    ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        ha="left",
        va="center",
        fontsize=size,
        color=color,
        weight=weight,
        linespacing=1.08,
        clip_on=True,
    )


def centered(ax, x: float, y: float, text: str, *, size: float, color: str = INK, weight: str = "normal") -> None:
    ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        ha="center",
        va="center",
        fontsize=size,
        color=color,
        weight=weight,
        linespacing=1.05,
        clip_on=True,
    )


def render(data_path: Path, output_dir: Path) -> tuple[Path, Path]:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    categories = data["paper_categories"]
    parts = data["harbor_fit_parts"]
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
            "pdf.fonttype": 42,
            "savefig.facecolor": WHITE,
            "figure.facecolor": WHITE,
        }
    )

    fig, axes = plt.subplots(1, 2, figsize=(7.1, 4.7), constrained_layout=False)
    fig.subplots_adjust(left=0.035, right=0.975, top=0.96, bottom=0.055, wspace=0.10)
    fig.add_artist(Line2D((0.5, 0.5), (0.11, 0.91), transform=fig.transFigure, color="#D9E0E6", linewidth=0.8))

    # Panel A shows only the paper taxonomy and model-scoring direction.
    ax = axes[0]
    ax.set_axis_off()
    label(ax, 0.0, 0.985, "A", size=12.5, weight="bold")
    label(ax, 0.075, 0.985, "MLIP Arena: models are scored", size=11.5, weight="bold")
    label(ax, 0.075, 0.915, "MLIP models run on atomic structures.", size=10.0, color=MUTED)

    pipeline = [
        (0.03, 0.795, 0.26, 0.085, BLUE_PALE, "MLIP\ncalculator", 9.2),
        (0.355, 0.795, 0.30, 0.085, TEAL_PALE, "Structures +\nworkflows", 9.2),
        (0.74, 0.795, 0.235, 0.085, AMBER_PALE, "Model-level\nphysical\noutcomes", 8.8),
    ]
    for x, y, w, h, face, text, size in pipeline:
        rounded_box(ax, x, y, w, h, face)
        centered(ax, x + w / 2, y + h / 2, text, size=size, weight="bold")
    for start, end in ((0.295, 0.345), (0.66, 0.735)):
        ax.add_patch(
            FancyArrowPatch(
                (start, 0.837), (end, 0.837),
                arrowstyle="-|>", mutation_scale=9, color=BLUE,
                linewidth=1.1, transform=ax.transAxes,
            )
        )

    label(ax, 0.03, 0.73, "PAPER TAXONOMY: FOUR PERSPECTIVES", size=10.0, color=BLUE, weight="bold")
    row_y = [0.60, 0.475, 0.35, 0.225]
    fills = [BLUE_PALE, TEAL_PALE, AMBER_PALE, ROSE_PALE]
    accents = [BLUE, TEAL, AMBER, ROSE]
    for i, (row, y) in enumerate(zip(categories, row_y)):
        rounded_box(ax, 0.03, y, 0.945, 0.095, fills[i], edge=LINE, lw=0.7)
        ax.add_patch(Rectangle((0.03, y), 0.012, 0.095, color=accents[i], transform=ax.transAxes, clip_on=True))
        label(ax, 0.06, y + 0.071, row["name"], size=9.6, weight="bold")
        label(ax, 0.06, y + 0.028, row["display_examples"], size=8.9, color=MUTED)
    label(ax, 0.03, 0.085, "Scored entity: an interatomic-potential model.", size=8.7, color=MUTED)

    # Panel B compares source evidence to Harbor's four agent-task parts.
    ax = axes[1]
    ax.set_axis_off()
    label(ax, 0.0, 0.985, "B", size=12.5, weight="bold")
    label(ax, 0.075, 0.985, "Harbor-Master: agent work is scored", size=11.5, weight="bold")
    label(ax, 0.075, 0.915, "Harbor scores agent-authored submissions.", size=10.0, color=MUTED)

    statuses = {
        "Absent": (ROSE_PALE, ROSE),
        "Different unit": (AMBER_PALE, AMBER),
        "Different target": (AMBER_PALE, AMBER),
    }
    row_y = [0.695, 0.545, 0.395, 0.245]
    for part, y in zip(parts, row_y):
        if part["name"] == "Task-scoped solver inputs and tools":
            status = "Different unit"
        elif part["name"] == "Evaluator for an agent submission":
            status = "Different target"
        else:
            status = "Absent"
        face, accent = statuses[status]
        rounded_box(ax, 0.03, y, 0.945, 0.125, WHITE, edge=LINE, lw=0.7)
        ax.add_patch(Rectangle((0.03, y), 0.012, 0.125, color=accent, transform=ax.transAxes, clip_on=True))
        label(ax, 0.06, y + 0.082, part["short_name"], size=10.0, weight="bold")
        label(ax, 0.06, y + 0.034, part["display_evidence"], size=9.2, color=MUTED)
        rounded_box(ax, 0.72, y + 0.062, 0.245, 0.042, face, edge=accent, lw=0.7)
        centered(ax, 0.8425, y + 0.083, status, size=7.2, color=accent, weight="bold")

    rounded_box(ax, 0.03, 0.075, 0.945, 0.09, "#F0F2F5", edge=INK, lw=0.85)
    centered(ax, 0.502, 0.12, "Faithful Harbor agent tasks generated: 0", size=9.4, weight="bold")

    output_dir.mkdir(parents=True, exist_ok=True)
    png = output_dir / "source-fit.png"
    pdf = output_dir / "source-fit.pdf"
    fig.savefig(png, dpi=300, metadata={"Software": "matplotlib"})
    fig.savefig(
        pdf,
        metadata={
            "Creator": "MLIP Arena source-fit schematic",
            "CreationDate": None,
            "ModDate": None,
        },
    )
    plt.close(fig)
    return png, pdf


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(__file__).with_name("figure-data.json"))
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "figures")
    args = parser.parse_args()
    png, pdf = render(args.data, args.output_dir)
    print(f"Rendered {png} and {pdf}")


if __name__ == "__main__":
    main()
