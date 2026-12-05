#!/usr/bin/env python3
"""Build the sanitized athlete-pilot registry from preserved Harbor jobs.

The raw jobs remain in ignored .work/ scratch. This script copies task output
artifacts and emits review receipts without copying agent logs or credentials.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRATCH = ROOT / ".work" / "benchmark-pilot"
PILOT = ROOT / "docs" / "benchmark-pilot"
RUNS = PILOT / "runs"

TASKS: dict[str, dict[str, Any]] = {
    "chipsff-ge169": {
        "name": "CHIPS-FF Ge-169",
        "source_task": "chipsff/mlearn-ge169-mace",
        "source_tree_sha256": "c4c4888dc5dcb01cdcf3d7c56acc33590bcd7c31e13d3273bb323ba76cb4dd0c",
        "overlay_tree_sha256": "86a22641e6c65f44b98577bce36ba9c4015bd45ca5e5a9af2c3a7c1a1afec26d",
        "task_checksum": "82b0a1c9ac71292b5acffb123fdd3ea9374bbd66907ca67ea9941ee97d08211f",
        "timeout_s": 900,
        "required_files": [
            "AI-MLFF-forces-mlearn_Ge-test-multimae.csv.zip",
            "AI-MLFF-stresses-mlearn_Ge-test-multimae.csv.zip",
            "mlearn_mace_job_info.json",
        ],
        "oracle_dir": ROOT / "docs/chipsff/derived_workflow/evidence/harbor_oracle/outputs",
    },
    "mlip-arena-cu2": {
        "name": "MLIP Arena Cu₂",
        "source_task": "mlip-arena/homonuclear-cu2-mace-mp",
        "source_tree_sha256": "02648941dcca58b5eb69f95be9b7d067422eed84ca784904579f1856645312b7",
        "overlay_tree_sha256": "5dec313dd5c177645c503d5d07ae2b57cc32b295c8fed9346bd9a54d5124f8df",
        "task_checksum": "b7bbf6a8d20abb896dc49fe442a88a5ea4cb3868c312c690874d58c307e11ac6",
        "timeout_s": 1200,
        "required_files": ["CuCu.extxyz", "metrics.json"],
        "oracle_dir": ROOT / "docs/mlip-arena/derived-cu2/reference-run",
    },
}

ACTORS: dict[str, dict[str, Any]] = {
    "qwen35-4b": {
        "label": "Qwen 3.5 4.7B Q4_K_M + Harbor qwen-coder 0.29.2",
        "digest": "96f38c742e0a10e194b237d2ffb8b55925ebfeed9d27df72688f565e773569e7",
        "effective_context": 32768,
        "runner": "qwen-coder",
        "runner_version": "0.29.2",
    },
    "qwen3-8b": {
        "label": "Qwen 3 8.2B Q4_K_M + Harbor qwen-coder 0.29.2",
        "digest": "500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41",
        "effective_context": 32768,
        "runner": "qwen-coder",
        "runner_version": "0.29.2",
    },
    "gpt6-luna": {
        "label": "GPT-6 Luna + Harbor Codex 0.163.0, reasoning low",
        "digest": None,
        "effective_context": None,
        "runner": "codex",
        "runner_version": "0.163.0",
    },
}

PRESENTATION_NOTES = {
    ("qwen35-4b", "chipsff-ge169"): "Verifier pass. Force and stress components exactly match the source Oracle values.",
    ("qwen35-4b", "mlip-arena-cu2"): "Verifier reject. metrics.json is absent; the submitted curve file has a nonstandard frame header.",
    ("qwen3-8b", "chipsff-ge169"): "Agent timeout. The required force archive was not delivered.",
    ("qwen3-8b", "mlip-arena-cu2"): "Agent timeout. The submission directory was not delivered.",
    ("gpt6-luna", "chipsff-ge169"): "No valid task response. Codex auth.json mode failed to load workspace-managed policies.",
    ("gpt6-luna", "mlip-arena-cu2"): "No valid task response. Harbor's API-key mode resolved an empty key.",
}

SCORED_JOBS: dict[tuple[str, str], str] = {
    ("qwen35-4b", "chipsff-ge169"): ".work/benchmark-pilot/jobs/qwen35-4b/pilot-v3-qwen35-4b-chipsff/chipsff-ge169__5QGozoi",
    ("qwen35-4b", "mlip-arena-cu2"): ".work/benchmark-pilot/jobs/qwen35-4b/pilot-qwen35-4b-mlip-cu2/mlip-arena-cu2__NKRZPbY",
    ("qwen3-8b", "chipsff-ge169"): ".work/benchmark-pilot/jobs/qwen3-8b/pilot-qwen3-8b-chipsff/chipsff-ge169__WVhN2Wb",
    ("qwen3-8b", "mlip-arena-cu2"): ".work/benchmark-pilot/jobs/qwen3-8b/pilot-qwen3-8b-mlip-cu2/mlip-arena-cu2__7Z2gVLW",
}

INFRA_ATTEMPTS = [
    {
        "actor_id": "gpt6-luna",
        "task_id": "chipsff-ge169",
        "job_path": ".work/benchmark-pilot/jobs/gpt6-luna/pilot-gpt6-luna-chipsff",
        "trial_id": "chipsff-ge169__UqYUXAP",
        "classification": "infrastructure_cancelled_before_response",
        "cause": "Repeated Responses endpoint connection failures under the task allowlist; stopped with no model response, verifier result, or output.",
    },
    {
        "actor_id": "gpt6-luna",
        "task_id": "chipsff-ge169",
        "job_path": ".work/benchmark-pilot/jobs/gpt6-luna/pilot-gpt6-luna-chipsff-v2",
        "trial_id": "chipsff-ge169__m4hYm8w",
        "classification": "infrastructure_authentication_failure",
        "cause": "API endpoint was reachable, but Harbor selected API-key mode with an empty key; Codex returned HTTP 401 before a task response.",
    },
    {
        "actor_id": "gpt6-luna",
        "task_id": "mlip-arena-cu2",
        "job_path": ".work/benchmark-pilot/jobs/gpt6-luna/pilot-gpt6-luna-mlip-cu2",
        "trial_id": "mlip-arena-cu2__ygPupTe",
        "classification": "infrastructure_authentication_failure",
        "cause": "API endpoint was reachable, but Harbor selected API-key mode with an empty key; Codex returned HTTP 401 before a task response.",
    },
    {
        "actor_id": "gpt6-luna",
        "task_id": "chipsff-ge169",
        "job_path": ".work/benchmark-pilot/jobs/gpt6-luna/pilot-gpt6-luna-chipsff-authjson",
        "trial_id": "chipsff-ge169__fti9p3A",
        "classification": "workspace_managed_policy_configuration_block",
        "cause": "Codex auth.json mode reached the service, then the CLI failed to load workspace-managed policies. No policy bypass was attempted and the model produced no task output; the separate verifier rejected the empty submission.",
    },
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def trial_metrics(result: dict[str, Any]) -> dict[str, Any]:
    verifier = result.get("verifier_result") or {}
    rewards = verifier.get("rewards") or {}
    return {"reward": rewards.get("reward")}


def output_root(trial_dir: Path, task_id: str) -> Path | None:
    candidates = (
        [trial_dir / "artifacts/app/artifacts"]
        if task_id == "chipsff-ge169"
        else [trial_dir / "artifacts/app/output"]
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def compare_chips_outputs(output_root_path: Path) -> dict[str, Any]:
    comparison: dict[str, Any] = {"compared_with": "positive source-workflow Oracle", "files": {}}
    for filename in TASKS["chipsff-ge169"]["required_files"][:2]:
        athlete_path = output_root_path / filename
        oracle_path = TASKS["chipsff-ge169"]["oracle_dir"] / filename
        if not (athlete_path.exists() and oracle_path.exists()):
            comparison["files"][filename] = {"available": False}
            continue
        with zipfile.ZipFile(athlete_path) as athlete_zip, zipfile.ZipFile(oracle_path) as oracle_zip:
            athlete_csv = next(name for name in athlete_zip.namelist() if name.endswith(".csv"))
            oracle_csv = next(name for name in oracle_zip.namelist() if name.endswith(".csv"))
            athlete_rows = list(csv.DictReader(athlete_zip.read(athlete_csv).decode().splitlines()))
            oracle_rows = list(csv.DictReader(oracle_zip.read(oracle_csv).decode().splitlines()))
        if len(athlete_rows) != 1 or len(oracle_rows) != 1:
            comparison["files"][filename] = {"available": True, "one_row_each": False}
            continue
        fields: dict[str, Any] = {}
        for field in ("target", "prediction"):
            a = [float(x) for x in athlete_rows[0][field].split(";")]
            o = [float(x) for x in oracle_rows[0][field].split(";")]
            fields[field] = {
                "components": len(a),
                "equal": a == o,
                "max_abs_difference": max((abs(x - y) for x, y in zip(a, o)), default=None),
            }
        comparison["files"][filename] = {"available": True, "fields": fields}

    athlete_info = output_root_path / "mlearn_mace_job_info.json"
    oracle_info = TASKS["chipsff-ge169"]["oracle_dir"] / "mlearn_mace_job_info.json"
    if athlete_info.exists() and oracle_info.exists():
        a, o = load_json(athlete_info), load_json(oracle_info)
        comparison["job_info"] = {
            field: {"athlete": a.get(field), "oracle": o.get(field), "equal": a.get(field) == o.get(field)}
            for field in ("forces_mae_Ge", "stresses_mae_Ge")
        }
    return comparison


def one_cell(actor_id: str, task_id: str, trial_relpath: str) -> dict[str, Any]:
    trial_dir = ROOT / trial_relpath
    result_path = trial_dir / "result.json"
    result = load_json(result_path)
    job_dir = trial_dir.parent
    job_result_path = job_dir / "result.json"
    job_result = load_json(job_result_path)
    task = TASKS[task_id]
    verifier_dir = trial_dir / "verifier"
    eval_path = verifier_dir / ("evaluation.json" if task_id == "chipsff-ge169" else "verification.json")
    evaluation = load_json(eval_path) if eval_path.exists() else None
    reward = trial_metrics(result)["reward"]
    exception = result.get("exception_info") or {}
    output = output_root(trial_dir, task_id)
    output_files = sorted(
        [path for path in output.rglob("*") if path.is_file() and path.name != "manifest.json"]
        if output else []
    )
    rel_run = Path("docs/benchmark-pilot/runs") / actor_id / task_id
    submitted_dir = ROOT / rel_run / "submitted"
    if submitted_dir.exists():
        shutil.rmtree(submitted_dir)
    artifacts: list[dict[str, Any]] = []
    for source in output_files:
        destination = submitted_dir / source.relative_to(output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        artifacts.append({
            "name": source.name,
            "bytes": source.stat().st_size,
            "sha256": sha256(source),
            "archive_path": (rel_run / "submitted" / source.relative_to(output)).as_posix(),
        })
    present_names = {entry["name"] for entry in artifacts}
    required = task["required_files"]
    complete = all(name in present_names for name in required)
    agent_result = result.get("agent_result") or {}
    execution = result.get("agent_execution") or {}
    start = datetime.fromisoformat(execution["started_at"].replace("Z", "+00:00")) if execution.get("started_at") else None
    finish = datetime.fromisoformat(execution["finished_at"].replace("Z", "+00:00")) if execution.get("finished_at") else None
    seconds = (finish - start).total_seconds() if start and finish else None

    if reward == 1.0 and not exception:
        state = "verified_pass"
        failure_class = None
    elif reward is not None:
        state = "verified_rejection_or_incomplete_submission"
        failure_class = (evaluation or {}).get("failure_class", "incomplete_or_invalid_submission")
        if exception.get("exception_type"):
            failure_class = "agent_execution_failure_with_rejected_submission"
    else:
        state = "unscored_infrastructure_failure"
        failure_class = "infrastructure_failure"

    row: dict[str, Any] = {
        "cell_id": f"{actor_id}__{task_id}",
        "role": "athlete_trial",
        "actor_id": actor_id,
        "actor_label": ACTORS[actor_id]["label"],
        "model_digest": ACTORS[actor_id]["digest"],
        "effective_context_tokens": ACTORS[actor_id]["effective_context"],
        "runner": ACTORS[actor_id]["runner"],
        "runner_version": ACTORS[actor_id]["runner_version"],
        "task_id": task_id,
        "task_name": task["name"],
        "source_task": task["source_task"],
        "source_tree_sha256": task["source_tree_sha256"],
        "runner_overlay_tree_sha256": task["overlay_tree_sha256"],
        "task_checksum": result.get("task_checksum"),
        "task_agent_timeout_s": task["timeout_s"],
        "job_id": job_result.get("id"),
        "trial_id": result.get("id"),
        "job_path_local": trial_relpath.rsplit("/", 1)[0],
        "trial_path_local": trial_relpath,
        "trial_name": result.get("trial_name"),
        "trial_uuid": result.get("id"),
        "started_at": result.get("started_at"),
        "finished_at": result.get("finished_at"),
        "agent_execution_seconds": round(seconds, 3) if seconds is not None else None,
        "tokens": {
            "input": agent_result.get("n_input_tokens"),
            "cached_input": agent_result.get("n_cache_tokens"),
            "output": agent_result.get("n_output_tokens"),
            "cost_usd": agent_result.get("cost_usd"),
        },
        "state": state,
        "reward": reward,
        "exception_type": exception.get("exception_type"),
        "failure_class": failure_class,
        "verifier": {
            "status": (evaluation or {}).get("status"),
            "reason": (evaluation or {}).get("reason") or ((evaluation or {}).get("failures") or [None])[0],
            "metrics": evaluation,
        },
        "artifact_contract": {
            "required": required,
            "present": sorted(present_names),
            "complete": complete,
            "artifacts": artifacts,
        },
        "raw_job_evidence_sha256": {
            "trial_result": sha256(result_path),
            "job_result": sha256(job_result_path),
            "job_log": sha256(job_dir / "job.log") if (job_dir / "job.log").exists() else None,
        },
    }
    if task_id == "chipsff-ge169" and output and output.exists():
        row["reference_comparison"] = compare_chips_outputs(output)
    if task_id == "mlip-arena-cu2" and output:
        extxyz = output / "CuCu.extxyz"
        first_line = extxyz.read_text(errors="replace").splitlines()[0] if extxyz.exists() and extxyz.stat().st_size else ""
        try:
            int(first_line.strip())
            has_atom_count_header = True
        except ValueError:
            has_atom_count_header = False
        row["curve_output_probe"] = {
            "extxyz_present": extxyz.exists(),
            "metrics_json_present": (output / "metrics.json").exists(),
            "first_line_is_atom_count": has_atom_count_header,
            "parser_status": "invalid_xyz_frame_header" if extxyz.exists() and not has_atom_count_header else "not_evaluated",
        }
    return row


def infra_attempt(entry: dict[str, str]) -> dict[str, Any]:
    job_dir = ROOT / entry["job_path"]
    job_result_path = job_dir / "result.json"
    result = load_json(job_result_path) if job_result_path.exists() else {}
    trial_path = next(job_dir.glob("*/result.json"), None)
    trial_result = load_json(trial_path) if trial_path else {}
    files = {"job_result": sha256(job_result_path) if job_result_path.exists() else None}
    if trial_path:
        files["trial_result"] = sha256(trial_path)
        exception_txt = trial_path.parent / "exception.txt"
        if exception_txt.exists():
            files["exception"] = sha256(exception_txt)
        agent_log = trial_path.parent / "agent/codex.txt"
        if agent_log.exists():
            files["agent_log"] = sha256(agent_log)
    job_log = job_dir / "job.log"
    if job_log.exists():
        files["job_log"] = sha256(job_log)
    return {
        "role": "infrastructure_attempt",
        "actor_id": entry["actor_id"],
        "task_id": entry["task_id"],
        "job_id": result.get("id"),
        "trial_id": trial_result.get("trial_name"),
        "trial_uuid": trial_result.get("id"),
        "job_path_local": entry["job_path"],
        "classification": entry["classification"],
        "cause": entry["cause"],
        "reward": None,
        "verifier_reward_observed": ((trial_result.get("verifier_result") or {}).get("rewards") or {}).get("reward"),
        "verifier_ran": bool(trial_result.get("verifier_result")),
        "token_counts": trial_result.get("agent_result"),
        "evidence_sha256": files,
        "included_in_athlete_denominator": False,
    }


def main() -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    cells: list[dict[str, Any]] = []
    for (actor_id, task_id), trial_relpath in SCORED_JOBS.items():
        cells.append(one_cell(actor_id, task_id, trial_relpath))

    infra = [infra_attempt(entry) for entry in INFRA_ATTEMPTS]
    for task_id in TASKS:
        actor_id = "gpt6-luna"
        attempts = [item for item in infra if item["actor_id"] == actor_id and item["task_id"] == task_id]
        cells.append({
            "cell_id": f"{actor_id}__{task_id}",
            "role": "athlete_trial_cell",
            "actor_id": actor_id,
            "actor_label": ACTORS[actor_id]["label"],
            "task_id": task_id,
            "task_name": TASKS[task_id]["name"],
            "state": "blocked_infrastructure_no_valid_trial",
            "reward": None,
            "failure_class": "workspace_managed_policy_configuration_block" if any(x["classification"] == "workspace_managed_policy_configuration_block" for x in attempts) else "authentication_or_endpoint_infrastructure_failure",
            "included_in_athlete_denominator": False,
            "attempts": attempts,
        })

    cells.sort(key=lambda row: (row["task_id"], row["actor_id"]))
    for row in cells:
        cell_dir = RUNS / row["actor_id"] / row["task_id"]
        cell_dir.mkdir(parents=True, exist_ok=True)
        (cell_dir / "receipt.json").write_text(json.dumps(row, indent=2, ensure_ascii=False) + "\n")
    data = {
        "schema_version": 1,
        "study_id": "harbor-materials-athlete-pilot-2026-12-02",
        "observed_at": datetime.now(timezone.utc).date().isoformat(),
        "protocol": "docs/benchmark-pilot/PROTOCOL.md",
        "runner_overlay": "docs/benchmark-pilot/runner-overlay-manifest-v2.json",
        "design": {
            "planned_cells": 6,
            "one_terminal_scored_trial_per_valid_cell": True,
            "concurrency": 1,
            "retries": 0,
            "human_baseline_measured": False,
            "task_contracts_are_derived_workflows": True,
        },
        "summary": {
            "qwen_valid_scored_cells": sum(1 for row in cells if row.get("role") == "athlete_trial"),
            "qwen_reward_passes": sum(1 for row in cells if row.get("role") == "athlete_trial" and row.get("reward") == 1.0),
            "qwen_reward_failures": sum(1 for row in cells if row.get("role") == "athlete_trial" and row.get("reward") == 0.0),
            "luna_valid_scored_cells": 0,
            "luna_infrastructure_attempts": len(infra),
        },
        "oracle_policy": "Only fixed known-answer outputs and verifier controls are canonical Oracle evidence. Athlete outputs, including a passing exact match, remain athlete_trial records.",
        "interpretation": [
            "Reward 1 means the fixed workflow output passed that derived task's verifier; it is not leaderboard parity or physical accuracy.",
            "CHIPS-FF scientific force/stress MAE and MLIP Arena curve errors are task-specific and are never added into one cross-task scalar.",
            "The two Qwen checkpoints are different generations and use one runner family; size-only causal claims are not identified.",
            "GPT-6 Luna has no valid scored trial because the API-key path resolved an empty key and the auth.json path failed to load workspace-managed policies. No policy bypass was attempted.",
        ],
        "cells": cells,
        "infrastructure_attempts": infra,
    }
    out = PILOT / "pilot-results.json"
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    slide_data = {
        "observed_at": data["observed_at"],
        "summary": data["summary"],
        "actors": [
            {"id": actor_id, "label": entry["label"]}
            for actor_id, entry in ACTORS.items()
        ],
        "tasks": [
            {"id": task_id, "label": task["name"]}
            for task_id, task in TASKS.items()
        ],
        "cells": [
            {
                "actor_id": row["actor_id"],
                "task_id": row["task_id"],
                "state": row["state"],
                "reward": row.get("reward"),
                "failure_class": row.get("failure_class"),
                "note": PRESENTATION_NOTES[(row["actor_id"], row["task_id"])],
                "agent_execution_seconds": row.get("agent_execution_seconds"),
                "tokens": row.get("tokens"),
                "required_artifacts_present": len(set((row.get("artifact_contract") or {}).get("required", [])) & set((row.get("artifact_contract") or {}).get("present", []))),
                "required_artifacts_total": len((row.get("artifact_contract") or {}).get("required", [])) or len(TASKS[row["task_id"]]["required_files"]),
                "infrastructure_attempts": len(row.get("attempts", [])),
                "verifier": row.get("verifier", {}).get("metrics") if row.get("verifier") else None,
            }
            for row in cells
        ],
        "source": "docs/benchmark-pilot/pilot-results.json",
    }
    slide_path = ROOT / "slides/harbor-materials-demo/data/pilot.json"
    slide_path.write_text(json.dumps(slide_data, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {out.relative_to(ROOT)} ({len(cells)} cells, {len(infra)} infrastructure attempts)")


if __name__ == "__main__":
    main()
