#!/usr/bin/env python3
"""Validate CHIPS-FF fit-gate evidence and source/figure provenance using stdlib only."""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_source_hashes(source_root: Path, expected: dict[str, str]) -> dict[str, str]:
    result = {}
    for relative_path, expected_digest in sorted(expected.items()):
        path = source_root / relative_path
        result[relative_path] = "missing" if not path.is_file() else ("pass" if sha256(path) == expected_digest else "mismatch")
    return result


def check_fit_gate(contract: dict, task_rows: list[dict[str, str]]) -> list[str]:
    problems = []
    if contract.get("decision", {}).get("generate_harbor_tasks") is not False:
        problems.append("adaptation contract does not fail closed on task generation")
    if contract.get("decision", {}).get("task_count") != 0:
        problems.append("adaptation contract must report zero generated tasks")
    if contract.get("native_agent_task_count") != 0:
        problems.append("adaptation contract must record zero native agent tasks")
    if not task_rows:
        problems.append("source-unit map is empty")
    if any(row.get("harbor_status") != "not_adapted" for row in task_rows):
        problems.append("source-unit map labels an inventory row as adapted")
    if any(row.get("solver_instruction") != "absent" for row in task_rows):
        problems.append("source-unit map implies source agent instructions exist")
    no_reference_markers = ("absent", "no agent reference", "not supplied", "not intended as an agent")
    if any(not any(marker in row.get("agent_reference_solution", "").lower() for marker in no_reference_markers) for row in task_rows):
        problems.append("source-unit map implies agent reference work exists")
    return problems


def read_task_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def png_dimensions(path: Path) -> list[int] | None:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return list(struct.unpack(">II", data[16:24]))


def validate_figures(evidence_dir: Path) -> tuple[list[str], dict]:
    ledger_path = evidence_dir / "figures" / "qa_ledger.json"
    if not ledger_path.is_file():
        return ["figure QA ledger is missing"], {}
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    problems = []
    outputs = ledger.get("outputs", [])
    if len(outputs) != 9:
        problems.append(f"expected 9 figure exports (A, B, composite × PNG/PDF/SVG), found {len(outputs)}")
    seen = set()
    for entry in outputs:
        relative = entry.get("file", "")
        path = evidence_dir / relative
        if relative in seen:
            problems.append(f"duplicate figure output path: {relative}")
        seen.add(relative)
        if entry.get("visual_status") != "pass":
            problems.append(f"visual QA is not passing for {relative}")
        if not path.is_file():
            problems.append(f"figure export is missing: {relative}")
            continue
        if entry.get("sha256") != sha256(path):
            problems.append(f"figure SHA256 mismatch: {relative}")
        suffix = path.suffix.lower()
        if suffix == ".png":
            dimensions = png_dimensions(path)
            if dimensions is None or entry.get("dimensions_px") != dimensions:
                problems.append(f"PNG signature or dimensions mismatch: {relative}")
        elif suffix == ".svg":
            try:
                root = ET.parse(path).getroot()
                if not root.tag.endswith("svg"):
                    problems.append(f"not an SVG root element: {relative}")
            except ET.ParseError:
                problems.append(f"SVG XML parse failed: {relative}")
        elif suffix == ".pdf":
            if path.read_bytes()[:5] != b"%PDF-":
                problems.append(f"PDF header is invalid: {relative}")
    composite_svg = evidence_dir / "figures" / "chipsff_table3_figure1.svg"
    plot_source = evidence_dir / "figures" / "plot_common.py"
    if composite_svg.is_file() and plot_source.is_file():
        svg_text = composite_svg.read_text(encoding="utf-8")
        plot_tree = ast.parse(plot_source.read_text(encoding="utf-8"))
        expected_models = []
        for node in plot_tree.body:
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "FIGURE_LABELS"
                for target in node.targets
            ):
                expected_models = ast.literal_eval(node.value)
                break
        missing_models = [model for model in expected_models if model not in svg_text]
        if not expected_models:
            problems.append("renderer has no literal FIGURE_LABELS list")
        elif missing_models:
            problems.append(f"composite SVG is missing model labels: {missing_models}")
    return problems, {"output_count": len(outputs), "outputs": outputs, "panel_checks": ledger.get("panel_checks", {})}


def build_validation(source_root: Path, evidence_dir: Path) -> dict:
    card = json.loads((evidence_dir / "source_card.json").read_text(encoding="utf-8"))
    contract = json.loads((evidence_dir / "adaptation_contract.json").read_text(encoding="utf-8"))
    task_rows = read_task_rows(evidence_dir / "task_map.csv")
    expected_commit = card["upstream_commit"]
    commit = subprocess.check_output(["git", "-C", str(source_root), "rev-parse", "HEAD"], text=True).strip()
    tag_commit = subprocess.check_output(["git", "-C", str(source_root), "rev-list", "-n", "1", "v2024.11.30"], text=True).strip()
    test_tree = ast.parse((source_root / "tests/test_run_chipsff.py").read_text(encoding="utf-8"))
    test_count = sum(isinstance(node, ast.FunctionDef) and node.name.startswith("test_") for node in test_tree.body)
    input_count = len(list((source_root / "chipsff/example_inputs").glob("*.json")))
    leaderboard_rows = [row for row in task_rows if row.get("identity_type") == "exact leaderboard URL slug"]
    hash_checks = check_source_hashes(source_root, card.get("source_file_sha256", {}))
    gate_problems = check_fit_gate(contract, task_rows)
    figure_problems, figure_inventory = validate_figures(evidence_dir)
    problems = []
    if commit != expected_commit:
        problems.append(f"source commit mismatch: expected {expected_commit}, got {commit}")
    if tag_commit != card.get("tag_v2024.11.30_commit"):
        problems.append("tag v2024.11.30 no longer matches recorded commit")
    if any(result != "pass" for result in hash_checks.values()):
        problems.append("one or more pinned source SHA256 checks failed")
    if test_count != 14:
        problems.append(f"expected 14 upstream pytest functions, found {test_count}")
    if input_count != 9 or contract.get("candidate_source_units", {}).get("example_workflow_configs") != input_count:
        problems.append(f"example workflow config count mismatch: {input_count}")
    if len(leaderboard_rows) != 10:
        problems.append(f"expected 10 exact JARVIS leaderboard URL slugs, found {len(leaderboard_rows)}")
    if len(task_rows) != 14:
        problems.append(f"expected 14 source-unit inventory rows, found {len(task_rows)}")
    if gate_problems:
        problems.extend(gate_problems)
    if figure_problems:
        problems.extend(figure_problems)

    report = {
        "schema_version": "1.0",
        "evidence_validation": "pass" if not problems else "fail",
        "adaptation_status": "not_adapted_fit_gate_failed",
        "source_commit": commit,
        "tag_v2024.11.30_commit": tag_commit,
        "source_file_sha256_checks": hash_checks,
        "source_counts": {
            "paper_materials": card["paper_reported_scope"]["materials"],
            "paper_models": card["paper_reported_scope"]["models"],
            "leaderboard_url_slugs": len(leaderboard_rows),
            "example_workflow_configs": input_count,
            "upstream_pytest_functions": test_count,
            "source_unit_inventory_rows": len(task_rows),
        },
        "harbor_task_count": 0,
        "evaluator_parity": "not_evaluated",
        "scientific_acceptance": "not_evaluated",
        "figure_validation": figure_inventory,
        "problems": problems,
        "scope_note": "This validates the pinned source inventory, fail-closed fit decision and figure artifacts. It is not a CHIPS-FF scientific rerun or Harbor task-evaluation result.",
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, default=REPO / ".work/chipsff-upstream")
    parser.add_argument("--output", type=Path, default=HERE / "validation.json")
    args = parser.parse_args()
    report = build_validation(args.source_dir.resolve(), HERE)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"evidence_validation": report["evidence_validation"], "adaptation_status": report["adaptation_status"], "problems": report["problems"]}, indent=2))
    return 0 if report["evidence_validation"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
