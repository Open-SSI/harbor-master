#!/usr/bin/env python3
"""Index the committed pre-pilot Oracle and negative-control run artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
CHIPS_EVIDENCE = Path("docs/chipsff/derived_workflow/evidence")
MLIP_RUNS = Path("docs/mlip-arena/derived-cu2/reference-run")
MLIP_RECEIPT = Path("docs/mlip-arena/derived-cu2/validation-receipt.json")


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text())
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def file_record(relative_path: Path) -> dict[str, Any]:
    path = ROOT / relative_path
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = path.read_bytes()
    return {
        "path": relative_path.as_posix(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def tree_records(relative_root: Path) -> list[dict[str, Any]]:
    root = ROOT / relative_root
    if not root.is_dir():
        raise FileNotFoundError(root)
    return [
        file_record(path.relative_to(ROOT))
        for path in sorted(root.rglob("*"))
        if path.is_file()
    ]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def chips_entry(label: str, role: str, claim_boundary: str) -> dict[str, Any]:
    relative_root = CHIPS_EVIDENCE / label
    root = ROOT / relative_root
    receipt = read_json(root / "receipt.json")
    verifier = read_json(root / "verifier-evaluation.json")
    job_result = read_json(root / "job-result.json")
    return {
        "run_id": f"chipsff-{label}",
        "benchmark": "CHIPS-FF",
        "task": receipt["task_name"],
        "role": role,
        "job_id": receipt.get("job_id"),
        "trial_id": receipt.get("trial_id"),
        "reward": receipt["reward"],
        "exceptions": job_result.get("stats", {}).get("n_errored_trials"),
        "verifier": verifier,
        "claim_boundary": claim_boundary,
        "files": tree_records(relative_root),
    }


def mlip_entry(label: str, role: str, claim_boundary: str) -> dict[str, Any]:
    receipt_relative = MLIP_RECEIPT
    receipt = read_json(ROOT / receipt_relative)
    oracle_data = receipt["harbor_runs"]
    run = oracle_data[label]
    if label == "oracle":
        evidence_root = MLIP_RUNS
        job_id = run.get("job_id")
        trial_id = run.get("trial_id")
        verifier = read_json(ROOT / MLIP_RUNS / "verification.json")
        metrics = read_json(ROOT / MLIP_RUNS / "metrics.json")
        files = tree_records(evidence_root)
    else:
        job_id = run.get("job_id")
        trial_id = None
        verifier_path = MLIP_RUNS / ("no-op-verification.json" if label == "no_op" else "malformed-verification.json")
        verifier = read_json(ROOT / verifier_path)
        metrics = None
        files = [file_record(verifier_path)]
    return {
        "run_id": f"mlip-arena-{label.replace('_', '-')}",
        "benchmark": "MLIP Arena",
        "task": "mlip-arena/homonuclear-cu2-mace-mp",
        "role": role,
        "job_id": job_id,
        "trial_id": trial_id,
        "reward": run["reward"],
        "exceptions": run["exceptions"],
        "verifier": verifier,
        "metrics": metrics,
        "claim_boundary": claim_boundary,
        "files": files,
        "supporting_files": [file_record(receipt_relative)],
    }


def build() -> dict[str, Any]:
    chips_task_reference = Path("tasks/chipsff/mlearn-ge169-mace/tests/reference_predictions.json")
    for label in ("harbor_oracle", "harbor_noop", "harbor_malformed"):
        run_root = ROOT / CHIPS_EVIDENCE / label
        receipt = read_json(run_root / "receipt.json")
        for relative, expected in receipt["hashes_sha256"].items():
            actual = sha256(run_root / relative)
            if actual != expected:
                raise ValueError(f"CHIPS receipt hash mismatch: {label}/{relative}")
    mlip_receipt = read_json(ROOT / MLIP_RECEIPT)
    mlip_oracle = mlip_receipt["harbor_runs"]["oracle"]["artifacts"]
    for key, relative in (("trajectory_sha256", MLIP_RUNS / "CuCu.extxyz"), ("metrics_sha256", MLIP_RUNS / "metrics.json")):
        if sha256(ROOT / relative) != mlip_oracle[key]:
            raise ValueError(f"MLIP Oracle receipt hash mismatch: {relative}")
    entries = [
        chips_entry(
            "harbor_oracle",
            "positive-source-workflow-oracle",
            "One Ge-169 fixed-checkpoint workflow reproduction; not a CHIPS-FF benchmark score or new MLIP accuracy claim.",
        ),
        chips_entry(
            "harbor_noop",
            "negative-no-op-control",
            "Expected verifier rejection of missing required outputs; not an athlete or scientific result.",
        ),
        chips_entry(
            "harbor_malformed",
            "negative-malformed-output-control",
            "Expected verifier rejection of malformed archive output; not an athlete or scientific result.",
        ),
        mlip_entry(
            "oracle",
            "positive-source-workflow-oracle",
            "One complete 618-frame fixed MACE-MP(M) Cu2 curve; not MLIP Arena model ranking or model-to-DFT accuracy.",
        ),
        mlip_entry(
            "no_op",
            "negative-no-op-control",
            "Expected verifier rejection of a missing submission directory; not an athlete or scientific result.",
        ),
        mlip_entry(
            "malformed",
            "negative-malformed-output-control",
            "Expected verifier rejection of a one-frame curve where 618 frames are required; not an athlete or scientific result.",
        ),
    ]
    for entry in entries:
        if entry["role"].startswith("positive") and entry["reward"] != 1.0:
            raise ValueError(f"Positive Oracle did not earn 1.0: {entry['run_id']}")
        if entry["role"].startswith("negative") and entry["reward"] != 0.0:
            raise ValueError(f"Negative control did not earn 0.0: {entry['run_id']}")
    return {
        "schema_version": 1,
        "evidence_cutoff": "2026-12-02",
        "generated_by": "docs/benchmark-pilot/build_oracle_registry.py",
        "interpretation": "Positive Oracle runs are known-answer workflow controls. No-op and malformed runs are negative controls. All are separate from the new athlete pilot.",
        "entries": entries,
        "supporting_files": [file_record(chips_task_reference)],
        "historical_infrastructure_note": {
            "benchmark": "MLIP Arena",
            "event": "An earlier Oracle trial failed because the verifier could not see /app/output; Harbor artifact transfer was then declared and the accepted Oracle/control runs passed.",
            "source": "docs/mlip-arena/REPORT.md",
            "classification": "artifact-transfer integration failure, not scientific failure",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/benchmark-pilot/oracle-registry.json"),
    )
    args = parser.parse_args()
    result = build()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"wrote {output.relative_to(ROOT)} with {len(result['entries'])} run entries")


if __name__ == "__main__":
    main()
