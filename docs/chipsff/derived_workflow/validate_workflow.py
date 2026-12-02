#!/usr/bin/env python3
"""Validate derived CHIPS-FF task tree, Harbor receipts, and measured figure evidence."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path


HERE = Path(__file__).resolve().parent
CHIPS_DIR = HERE.parent
REPO = CHIPS_DIR.parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task_files(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }


def check_receipt(directory: Path, receipt_name: str, problems: list[str]) -> dict:
    receipt_path = directory / receipt_name
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    for relative, expected in receipt.get("hashes_sha256", {}).items():
        candidate = directory / relative
        if not candidate.is_file():
            problems.append(f"receipt artifact missing: {candidate.relative_to(REPO)}")
        elif sha256(candidate) != expected:
            problems.append(f"receipt SHA256 mismatch: {candidate.relative_to(REPO)}")
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--harbor-bin", type=Path, default=Path(shutil.which("harbor")) if shutil.which("harbor") else None)
    parser.add_argument("--output", type=Path, default=HERE / "workflow_validation.json")
    args = parser.parse_args()

    problems: list[str] = []
    contract = json.loads((HERE / "workflow_variant_contract.json").read_text(encoding="utf-8"))
    task_root = REPO / "tasks/chipsff/mlearn-ge169-mace"
    manifest = json.loads((HERE / "task_tree_manifest.json").read_text(encoding="utf-8"))
    actual_files = task_files(task_root)
    actual_tree_hash_payload = "".join(f"{path}\0{digest}\n" for path, digest in sorted(actual_files.items()))
    actual_tree_hash = hashlib.sha256(actual_tree_hash_payload.encode("utf-8")).hexdigest()
    if actual_files != manifest.get("files") or actual_tree_hash != manifest.get("tree_sha256"):
        problems.append("tracked Harbor task tree does not match task_tree_manifest.json")
    if manifest.get("adapter_regeneration", {}).get("tracked_task_matches_generated_output") is not True:
        problems.append("tracked task does not have a recorded adapter regeneration match")

    task_contract = json.loads((task_root / "adaptation.json").read_text(encoding="utf-8"))
    task_toml = tomllib.loads((task_root / "task.toml").read_text(encoding="utf-8"))
    if contract["source"]["native_agent_task_count"] != 0 or contract["source"]["native_source_parity"] is not False:
        problems.append("native source-fit boundary must remain zero tasks / no parity")
    if contract["derived_workflow"]["task_count"] != 1 or contract["derived_workflow"]["source_parity"] is not False:
        problems.append("derived workflow task count/parity boundary is invalid")
    if task_contract.get("source_native_task") is not False or task_contract.get("source_parity") is not False:
        problems.append("task adaptation manifest incorrectly claims native source task or parity")
    if task_toml.get("schema_version") != "1.4":
        problems.append("Harbor task schema is not 1.4")
    if task_toml.get("artifacts") != ["/app/artifacts"]:
        problems.append("task-level /app/artifacts transfer is missing")
    if task_toml.get("verifier", {}).get("environment_mode") != "separate":
        problems.append("verifier is not configured as separate")

    oracle_dir = HERE / "evidence/harbor_oracle"
    noop_dir = HERE / "evidence/harbor_noop"
    malformed_dir = HERE / "evidence/harbor_malformed"
    oracle = check_receipt(oracle_dir, "receipt.json", problems)
    noop = check_receipt(noop_dir, "receipt.json", problems)
    malformed = check_receipt(malformed_dir, "receipt.json", problems)
    if oracle.get("reward") != 1.0 or oracle.get("verifier_evaluation", {}).get("status") != "pass":
        problems.append("Harbor Oracle receipt does not show reward 1 / pass")
    if noop.get("reward") != 0.0 or noop.get("verifier_evaluation", {}).get("status") != "fail":
        problems.append("Harbor no-op receipt does not show expected reward 0 / fail")
    malformed_contract = contract["harbor"].get("malformed_zip_harbor_trial", {})
    malformed_evaluation = malformed.get("verifier_evaluation", {})
    if malformed.get("reward_valid") is not True or malformed.get("reward") != 0.0:
        problems.append("Harbor malformed-ZIP receipt does not show a valid reward 0")
    if malformed.get("exception_info") is not None or malformed_evaluation.get("status") != "fail":
        problems.append("Harbor malformed-ZIP control did not fail cleanly in the verifier")
    if malformed_evaluation.get("failure_class") != "invalid_or_incomplete_submission":
        problems.append("Harbor malformed-ZIP control has an unexpected failure class")
    if malformed_contract.get("job_id") != malformed.get("job_id") or malformed_contract.get("trial_id") != malformed.get("trial_id"):
        problems.append("malformed-ZIP contract IDs do not match the evidence receipt")
    transferred = json.loads((oracle_dir / "artifact-manifest.json").read_text(encoding="utf-8"))
    if not any(item.get("source") == "/app/artifacts" and item.get("status") == "ok" for item in transferred):
        problems.append("Oracle artifact manifest does not confirm /app/artifacts transfer")

    ledger_path = CHIPS_DIR / "figures/workflow/qa_ledger.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    outputs = ledger.get("outputs", [])
    if len(outputs) != 9:
        problems.append(f"expected 9 workflow figure exports, found {len(outputs)}")
    for item in outputs:
        path = CHIPS_DIR / "figures/workflow" / item.get("file", "")
        if not path.is_file() or sha256(path) != item.get("sha256"):
            problems.append(f"workflow figure missing or hash mismatch: {item.get('file')}")
        if item.get("visual_status") != "pass":
            problems.append(f"workflow figure lacks final-size visual pass: {item.get('file')}")
    for relative, expected_rows in (("force_components.csv", 36), ("stress_unique_components.csv", 6)):
        with (CHIPS_DIR / "figures/workflow/data" / relative).open(newline="", encoding="utf-8") as stream:
            count = sum(1 for _ in csv.DictReader(stream))
        if count != expected_rows:
            problems.append(f"workflow figure data row count mismatch in {relative}: {count}")

    test_source = (REPO / "tests/test_chipsff_workflow.py").read_text(encoding="utf-8")
    required_tests = (
        "test_adapter_is_deterministic_and_keeps_parity_boundary",
        "test_adapter_rejects_modified_pinned_source",
        "test_verifier_accepts_pinned_source_outputs_and_rejects_noop",
        "test_verifier_rejects_a_wrong_prediction",
        "test_verifier_rejects_a_malformed_zip",
        "test_verifier_tolerance_boundary_is_inclusive",
    )
    missing_tests = [name for name in required_tests if name not in test_source]
    if missing_tests:
        problems.append(f"focused regression tests are missing: {missing_tests}")
    test_receipt_path = HERE / "focused_test_receipt.json"
    test_receipt = json.loads(test_receipt_path.read_text(encoding="utf-8")) if test_receipt_path.is_file() else {}
    test_runs = test_receipt.get("runs", [])
    if not test_runs or any(run.get("exit_code") != 0 or run.get("passed") != 6 or run.get("failed") != 0 for run in test_runs):
        problems.append("focused test receipt does not record six passing tests")

    harbor_lint = {"status": "not_run", "command": None, "findings": None}
    if args.harbor_bin:
        completed = subprocess.run(
            [str(args.harbor_bin), "lint", str(task_root), "--json"],
            check=False, capture_output=True, text=True,
        )
        try:
            findings = json.loads(completed.stdout)
        except json.JSONDecodeError:
            findings = completed.stdout.strip()
        harbor_lint = {
            "status": "pass" if completed.returncode == 0 and findings == [] else "fail",
            "command": "harbor lint tasks/chipsff/mlearn-ge169-mace --json",
            "findings": findings,
        }
        if harbor_lint["status"] != "pass":
            problems.append("Harbor lint did not pass with an empty finding list")

    result = {
        "schema_version": "1.0",
        "status": "pass" if not problems else "fail",
        "source_fit": {"native_agent_tasks": 0, "source_parity": False},
        "derived_workflow": {"task_count": 1, "task_id": "mlearn-ge169-mace", "source_parity": False},
        "task_tree": {"file_count": len(actual_files), "tree_sha256": actual_tree_hash, "manifest_match": actual_files == manifest.get("files"), "adapter_regeneration_match": manifest.get("adapter_regeneration", {}).get("tracked_task_matches_generated_output")},
        "harbor_schema": {"schema_version": task_toml.get("schema_version"), "separate_verifier": task_toml.get("verifier", {}).get("environment_mode"), "artifact_transfer": task_toml.get("artifacts")},
        "harbor_lint": harbor_lint,
        "focused_tests": {"status": "pass" if test_runs and all(run.get("exit_code") == 0 and run.get("passed") == 6 and run.get("failed") == 0 for run in test_runs) else "fail", "runs": test_runs},
        "oracle": {"reward": oracle.get("reward"), "evaluation": oracle.get("verifier_evaluation")},
        "noop": {"reward": noop.get("reward"), "evaluation": noop.get("verifier_evaluation")},
        "malformed_zip": {"unit_test_present": "test_verifier_rejects_a_malformed_zip" in required_tests, "harbor_trial": {"reward": malformed.get("reward"), "reward_valid": malformed.get("reward_valid"), "evaluation": malformed_evaluation, "job_id": malformed.get("job_id"), "trial_id": malformed.get("trial_id")}},
        "figure": {"exports": len(outputs), "status": ledger.get("status"), "qa_ledger": "figures/workflow/qa_ledger.json"},
        "problems": problems,
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "problems": problems, "harbor_lint": harbor_lint["status"]}, indent=2))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
