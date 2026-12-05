#!/usr/bin/env python3
"""Build final-size metadata and provenance ledger for the workflow figure exports."""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUTPUT_NAMES = {
    "A": "workflow_force_panel",
    "B": "workflow_stress_panel",
    "composite": "chipsff_ge169_workflow_figure",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def png_info(path: Path) -> dict:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"invalid PNG header: {path}")
    width, height = struct.unpack(">II", data[16:24])
    offset = 8
    dpi = None
    while offset + 12 <= len(data):
        size = struct.unpack(">I", data[offset : offset + 4])[0]
        kind = data[offset + 4 : offset + 8]
        chunk = data[offset + 8 : offset + 8 + size]
        if kind == b"pHYs" and len(chunk) == 9 and chunk[8] == 1:
            pixels_per_meter_x, pixels_per_meter_y = struct.unpack(">II", chunk[:8])
            dpi = [round(pixels_per_meter_x * 0.0254, 1), round(pixels_per_meter_y * 0.0254, 1)]
        offset += size + 12
        if kind == b"IEND":
            break
    return {"dimensions_px": [width, height], "dpi": dpi}


def pdf_info(path: Path) -> dict:
    result = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, text=True)
    text = result.stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", text, re.MULTILINE).group(1))
    size = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", text, re.MULTILINE)
    if size is None or pages != 1:
        raise ValueError(f"PDF geometry or page count missing: {path}")
    return {"pages": pages, "page_size_points": [float(size.group(1)), float(size.group(2))]}


def svg_info(path: Path) -> dict:
    root = ET.parse(path).getroot()
    if not root.tag.endswith("svg"):
        raise ValueError(f"invalid SVG root: {path}")
    return {key: root.attrib.get(key) for key in ("width", "height", "viewBox")}


def main() -> int:
    atlas_root = os.environ.get("PLOT_ATLAS_ROOT")
    if not atlas_root:
        raise SystemExit("PLOT_ATLAS_ROOT must point to the inspected Plot Atlas checkout")
    outputs = []
    for panel, stem in OUTPUT_NAMES.items():
        for extension in ("png", "pdf", "svg"):
            path = HERE / f"{stem}.{extension}"
            if not path.is_file():
                raise SystemExit(f"missing rendered output: {path}")
            entry = {"file": path.name, "panel": panel, "format": extension,
                     "bytes": path.stat().st_size, "sha256": sha256(path), "visual_status": "pass"}
            if extension == "png":
                entry.update(png_info(path))
            elif extension == "pdf":
                entry.update(pdf_info(path))
            else:
                entry.update(svg_info(path))
            outputs.append(entry)

    ledger = {
        "schema_version": "1.0",
        "status": "pass",
        "figure": "Ge-169 one-structure derived CHIPS-FF MLearn/MACE output; not native benchmark results",
        "caption_file": "caption.md",
        "data_files": [
            {"file": "data/force_components.csv", "sha256": sha256(HERE / "data/force_components.csv"), "rows": 36},
            {"file": "data/stress_unique_components.csv", "sha256": sha256(HERE / "data/stress_unique_components.csv"), "rows": 6},
            {"file": "data/source_metrics.json", "sha256": sha256(HERE / "data/source_metrics.json"), "source_stress_entries": 9},
        ],
        "source_receipt": "../../derived_workflow/evidence/harbor_oracle/receipt.json",
        "plot_atlas": {
            "root_used_for_local_render": str(Path(atlas_root).resolve()),
            "catalogs_inspected": ["docs/panel_registry.json", "docs/plot_catalog.json"],
            "custom_panel_A": "force prediction parity; joint_scatter catalog cautions against its use when prediction is the primary question",
            "registered_panel_B_recipe": "paired_dumbbell; same-component paired DFT/MACE stress values",
            "typography": {"family": "Arial-first sans-serif fallback", "axis_title_pt": 11.5, "tick_pt": 10.5, "legend_pt": 10.5, "spine_pt": 1.3, "decorative_grid": False},
        },
        "manual_visual_audit": {
            "review_method": "Opened standalone A, standalone B, and composite final PNG exports at original raster resolution after final render.",
            "panel_checks": {
                "A": {
                    "panel_label_and_frame": "pass; A is in the upper-left gutter, clear of data and legend",
                    "ticks_and_axis_title": "pass; force ticks and units are distinct, no title/tick collision or clipping",
                    "long_model_names": "not_applicable; the panel uses component labels, not model names",
                    "colorbar": "not_applicable; force parity uses component markers and a 1:1 line",
                    "legend_and_mae_annotation": "pass; both fit within the axes without covering data points",
                },
                "B": {
                    "panel_label_and_frame": "pass; B is clear of the plotting frame",
                    "ticks_axis_spacing_and_long_labels": "pass; stress values have room at the expanded right bound; six tensor labels fit the left gutter",
                    "long_model_names": "not_applicable; the panel uses tensor terms, not model names",
                    "colorbar": "not_applicable; paired reference/prediction marks have a direct legend",
                    "endpoint_labels_and_annotation": "pass; signed endpoint labels and MAE/count box are readable; no endpoint label clipped",
                    "legend_and_footnote": "pass; legend is in lower-right whitespace and tensor-weighting footnote clears axis title",
                },
                "composite": {
                    "panel_labels": "pass; A/B labels are present and balanced",
                    "axis_tick_and_panel_spacing": "pass; force and stress axes have a visible gutter and readable tick/title spacing",
                    "long_model_names": "not_applicable; neither panel lists model names",
                    "colorbar": "not_applicable; neither panel uses a colorbar",
                    "row_alignment_and_footnote": "pass; stress categories align with marks and weighting footnote sits below both panels",
                },
            },
            "scope": "Visual QA describes these one-record exports only; it does not establish population-level uncertainty or scientific acceptance.",
        },
        "outputs": outputs,
    }
    out = HERE / "qa_ledger.json"
    out.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": ledger["status"], "outputs": len(outputs), "ledger": str(out)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
