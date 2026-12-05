#!/usr/bin/env python3
"""Audit whether a pinned MLIP Arena checkout contains native Harbor agent tasks.

This is a source-fit diagnostic, not a Harbor adapter and not a scientific
benchmark run. It uses only the Python standard library and performs no network
requests.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import tomllib
from pathlib import Path
from typing import Any


SOURCE_PIN = "6239aea513c494aeab237fc96ef133b9b1cc204f"
RELEVANT_FILES = (
    "README.md",
    "pyproject.toml",
    "mlip_arena/tasks/README.md",
    "mlip_arena/tasks/registry.yaml",
    "mlip_arena/tasks/optimize.py",
    "mlip_arena/tasks/eos.py",
    "mlip_arena/tasks/ev.py",
    "mlip_arena/tasks/md.py",
    "mlip_arena/tasks/phonon.py",
    "mlip_arena/tasks/neb.py",
    "mlip_arena/tasks/elasticity.py",
    "mlip_arena/models/registry.yaml",
    "benchmarks/submit.py",
    "serve/leaderboard.py",
)

PAPER_PERSPECTIVES = (
    {
        "name": "Asymptotic behaviors",
        "examples": ["equation of state", "diatomic curves"],
        "source_paths": ["benchmarks/diatomics", "benchmarks/eos_bulk", "benchmarks/ev"],
    },
    {
        "name": "Stability and reactivity",
        "examples": ["compression", "heating", "combustion"],
        "source_paths": ["benchmarks/stability", "benchmarks/combustion"],
    },
    {
        "name": "Distribution shifts",
        "examples": ["energy conservation", "differential entropy", "force rotational equivariance"],
        "source_paths": ["benchmarks/force_equivariance", "mlip_arena/flows/conservation.py"],
    },
    {
        "name": "Thermodynamic properties",
        "examples": ["vacancy migration", "dynamical stability", "phase transition", "gas adsorption"],
        "source_paths": ["benchmarks/vacancy_migration", "benchmarks/c2db", "benchmarks/mof"],
    },
)

HARBOR_PARTS = (
    {
        "part": "Agent instruction and requested submission",
        "status": "absent",
        "evidence": "Upstream materials describe calculations to run as an MLIP researcher; no solver-agent instruction or response schema is defined.",
    },
    {
        "part": "Task-scoped solver inputs and tools",
        "status": "different unit",
        "evidence": "The package supplies ASE structures, model/calculator interfaces, and Prefect workflows, but not a fixed per-agent task package.",
    },
    {
        "part": "Evaluator for an agent submission",
        "status": "different target",
        "evidence": "Analysis and leaderboard code evaluates MLIP predictions and physical behavior; it does not grade an agent-authored answer.",
    },
    {
        "part": "Reference solution for an agent",
        "status": "absent",
        "evidence": "Pretrained MLIPs and benchmark results are evaluated systems/artifacts, not a reference agent response.",
    },
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_revision(source: Path) -> str | None:
    if not (source / ".git").exists():
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip()


def top_level_yaml_keys(path: Path) -> list[str]:
    """Read top-level registry names without importing PyYAML."""
    keys: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([A-Za-z0-9][^:#]*):(?:\s*(?:#.*)?)$", line)
        if match:
            keys.append(match.group(1).strip())
    return keys


def prefect_task_functions(source: Path) -> list[str]:
    found: list[str] = []
    task_root = source / "mlip_arena" / "tasks"
    for path in sorted(task_root.glob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                call = decorator.func if isinstance(decorator, ast.Call) else decorator
                if isinstance(call, ast.Name) and call.id == "task":
                    found.append(f"{path.relative_to(source).as_posix()}::{node.name}")
                    break
                if isinstance(call, ast.Attribute) and call.attr == "task":
                    found.append(f"{path.relative_to(source).as_posix()}::{node.name}")
                    break
    return sorted(found)


def agent_task_files(source: Path) -> dict[str, list[str]]:
    """Find the Harbor-like file names, excluding Git metadata and caches."""
    requested = {
        "instruction": "instruction.md",
        "task_config": "task.toml",
        "reference_solution": "solve.sh",
        "task_verifier": "test.sh",
    }
    result: dict[str, list[str]] = {}
    for label, name in requested.items():
        paths = []
        for path in source.rglob(name):
            relative = path.relative_to(source)
            if any(part in {".git", ".pytest_cache", "__pycache__"} for part in relative.parts):
                continue
            paths.append(relative.as_posix())
        result[label] = sorted(paths)
    return result


def lfs_pointer_paths(source: Path) -> list[str]:
    pointers: list[str] = []
    for path in sorted(source.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            with path.open("rb") as stream:
                first_line = stream.readline(160)
        except OSError:
            continue
        if first_line.startswith(b"version https://git-lfs.github.com/spec/v1"):
            pointers.append(path.relative_to(source).as_posix())
    return pointers


def audit_source(source: Path, expected_commit: str | None = SOURCE_PIN) -> dict[str, Any]:
    source = source.resolve()
    missing = [rel for rel in RELEVANT_FILES if not (source / rel).is_file()]
    if missing:
        raise FileNotFoundError("pinned source is missing required files: " + ", ".join(missing))

    package = tomllib.loads((source / "pyproject.toml").read_text(encoding="utf-8"))
    revision = git_revision(source)
    file_hashes = {
        rel: sha256(source / rel)
        for rel in RELEVANT_FILES
    }
    page_roster = top_level_yaml_keys(source / "mlip_arena" / "tasks" / "registry.yaml")
    model_roster = top_level_yaml_keys(source / "mlip_arena" / "models" / "registry.yaml")
    leaderboard_roster = top_level_yaml_keys(source / "mlip_arena" / "tasks" / "registry.yaml")

    return {
        "schema_version": 1,
        "benchmark": "MLIP Arena",
        "classification": "scientific_model_evaluation",
        "decision": "not_adaptable_as_faithful_harbor_agent_benchmark",
        "native_harbor_agent_task_count": 0,
        "generated_harbor_task_count": 0,
        "curation_eligible": False,
        "production_ready": False,
        "source": {
            "commit": revision,
            "expected_commit": expected_commit,
            "commit_matches_pin": revision == expected_commit if expected_commit else None,
            "package_version": package.get("project", {}).get("version"),
            "file_sha256": file_hashes,
        },
        "rosters": {
            "native_prefect_task_functions": prefect_task_functions(source),
            "current_leaderboard_pages": page_roster,
            "model_registry_keys": model_roster,
        },
        "git_lfs_pointer_count_in_checkout": len(lfs_pointer_paths(source)),
        "git_lfs_pointer_examples": lfs_pointer_paths(source)[:12],
        "agent_task_files_found": agent_task_files(source),
        "paper_perspectives": list(PAPER_PERSPECTIVES),
        "harbor_four_part_fidelity": list(HARBOR_PARTS),
        "interpretation": (
            "The source evaluates interatomic-potential models by running atomistic workflows and aggregating physical "
            "outcomes. It does not define agent instructions, agent submissions, an agent-response evaluator, or "
            "reference agent solutions. Generating Harbor tasks would introduce a new task and target."
        ),
        "execution_status": "not_run",
        "execution_reason": (
            "No solver task can be generated faithfully from this source. Upstream scientific workflows were not "
            "run; the pinned Git checkout contains Git-LFS pointer files for several result/data artifacts."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-commit", default=SOURCE_PIN)
    args = parser.parse_args()
    result = audit_source(args.source_dir, args.expected_commit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "decision": result["decision"],
        "native_harbor_agent_task_count": result["native_harbor_agent_task_count"],
        "source_commit": result["source"]["commit"],
        "commit_matches_pin": result["source"]["commit_matches_pin"],
        "output": str(args.output),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
