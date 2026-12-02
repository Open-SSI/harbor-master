#!/usr/bin/env python3
"""Validate the published MLIP Arena source-fit figure and its QA ledger."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import struct
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate(root: Path, ledger_path: Path, repeat: bool) -> dict:
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    checks: list[dict] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "status": "pass" if passed else "fail", "detail": detail})
        if not passed:
            raise ValueError(f"{name} failed: {detail}")

    record("qa ledger status", ledger.get("status") == "pass", str(ledger.get("status")))
    expected_artifacts = {"docs/mlip-arena/figures/source-fit.png", "docs/mlip-arena/figures/source-fit.pdf"}
    listed_artifacts = {item["path"] for item in ledger.get("artifacts", [])}
    record("artifact inventory", listed_artifacts == expected_artifacts, repr(sorted(listed_artifacts)))

    inventory: dict[str, dict] = {}
    for item in ledger["artifacts"]:
        path = root / item["path"]
        digest = sha256(path)
        record(f"{item['format']} file hash", digest == item["sha256"], digest)
        if item["format"] == "PNG":
            data = path.read_bytes()
            dimensions = struct.unpack(">II", data[16:24])
            record("PNG signature", data[:8] == b"\x89PNG\r\n\x1a\n", path.name)
            record("PNG final pixel dimensions", list(dimensions) == item["pixels"], repr(list(dimensions)))
            dpi = None
            offset = 8
            while offset + 12 <= len(data):
                length = struct.unpack(">I", data[offset : offset + 4])[0]
                kind = data[offset + 4 : offset + 8]
                chunk = data[offset + 8 : offset + 8 + length]
                if kind == b"pHYs" and len(chunk) == 9 and chunk[8] == 1:
                    xppm, yppm = struct.unpack(">II", chunk[:8])
                    dpi = [round(xppm * 0.0254, 3), round(yppm * 0.0254, 3)]
                    break
                offset += 12 + length
            record("PNG physical resolution", dpi is not None and all(abs(value - 300) < 0.1 for value in dpi), repr(dpi))
            physical = [round(dimensions[0] / 300, 3), round(dimensions[1] / 300, 3)]
            intended_physical = [value / ledger["intended_placement"]["dpi_for_png"] for value in ledger["intended_placement"]["raster_dimensions_px"]]
            record(
                "PNG physical size",
                all(abs(a - b) < 0.01 for a, b in zip(physical, intended_physical)),
                repr(physical),
            )
            inventory[item["format"]] = {"sha256": digest, "pixels": list(dimensions), "dpi": dpi, "physical_size_inches": physical}
        elif item["format"] == "PDF":
            data = path.read_bytes()
            record("PDF header", data.startswith(b"%PDF-"), data[:8].decode("ascii", "replace"))
            media_box = re.search(rb"/MediaBox\s*\[\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*\]", data)
            record("PDF page box present", media_box is not None, "MediaBox in PDF page tree")
            x0, y0, x1, y1 = (float(value) for value in media_box.groups())
            page_points = [round(x1 - x0, 3), round(y1 - y0, 3)]
            physical = [round(value / 72, 3) for value in page_points]
            embedded_fonts = b"/FontFile2" in data or b"/FontFile3" in data or b"/FontFile " in data
            embedded_images = b"/Subtype /Image" in data
            record("PDF page dimensions", page_points == item["page_size_points"], repr(page_points))
            record("PDF physical size", all(abs(a - b) < 0.01 for a, b in zip(physical, item["physical_size_inches"])), repr(physical))
            record("PDF fonts embedded", embedded_fonts and item.get("embedded_fonts") is True, str(embedded_fonts))
            record("PDF remains vector", not embedded_images and item.get("embedded_raster_images") is False, f"embedded raster images: {embedded_images}")
            inventory[item["format"]] = {
                "sha256": digest,
                "physical_size_inches": physical,
                "page_size_points": page_points,
                "fonts_embedded": embedded_fonts,
                "embedded_raster_images": embedded_images,
            }
        visual = item.get("visual_inspection", {})
        record(f"{item['format']} visual inspection", visual.get("result") == "pass", visual.get("method", "missing"))

    visual_rows = ledger.get("panel_checks", [])
    record("panel QA coverage", [row.get("panel") for row in visual_rows] == ["A", "B"], repr([row.get("panel") for row in visual_rows]))
    panel_failures = [
        f"{row.get('panel')}:{key}={value}"
        for row in visual_rows
        for key, value in row.get("checks", {}).items()
        if value not in {"pass", "not_applicable_schematic"}
    ]
    record("panel final-size layout QA", not panel_failures, "; ".join(panel_failures) or "all listed checks pass")
    excluded_svgs = [item for item in ledger.get("excluded_artifacts", []) if item.get("format") == "SVG"]
    svg_absent = not (root / "docs/mlip-arena/figures/source-fit.svg").exists()
    record("rejected SVG excluded", len(excluded_svgs) == 1 and excluded_svgs[0].get("status") == "failed_and_removed" and svg_absent, "SVG is absent from the figure inventory and filesystem")

    deterministic = {"requested": repeat, "status": "not_run"}
    if repeat:
        script_path = root / "docs/mlip-arena/render_source_fit.py"
        spec = importlib.util.spec_from_file_location("mlip_arena_render_source_fit", script_path)
        if spec is None or spec.loader is None:
            raise ValueError("Unable to import figure renderer")
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        with tempfile.TemporaryDirectory(prefix="mlip-arena-figure-") as tmp:
            repeated_png, repeated_pdf = renderer.render(root / "docs/mlip-arena/figure-data.json", Path(tmp))
            repeated = {"PNG": sha256(repeated_png), "PDF": sha256(repeated_pdf)}
        expected = {item["format"]: item["sha256"] for item in ledger["artifacts"]}
        deterministic_pass = repeated == expected
        record("deterministic repeat render", deterministic_pass, json.dumps(repeated, sort_keys=True))
        deterministic = {"requested": True, "status": "pass", "repeat_sha256": repeated}

    return {
        "schema_version": "1.0",
        "validator": "docs/mlip-arena/validate_figure.py",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "figure": ledger.get("figure"),
        "status": "pass",
        "artifact_checks": inventory,
        "deterministic_repeat": deterministic,
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--ledger", type=Path, default=Path(__file__).with_name("figure-qa.json"))
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("figure-validation.json"))
    parser.add_argument("--deterministic-repeat", action="store_true")
    args = parser.parse_args()
    receipt = validate(args.root.resolve(), args.ledger.resolve(), args.deterministic_repeat)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"Figure validation {receipt['status']}: {args.output}")


if __name__ == "__main__":
    main()
