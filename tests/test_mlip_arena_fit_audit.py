"""Regression tests for the MLIP Arena source-fit gate.

The fixture tests the diagnostic only; it does not create or claim benchmark
scientific results.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path


AUDIT_PATH = Path(__file__).parents[1] / "docs" / "mlip-arena" / "fit_audit.py"
SPEC = importlib.util.spec_from_file_location("mlip_arena_fit_audit", AUDIT_PATH)
assert SPEC is not None and SPEC.loader is not None
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def _source_tree(tmp_path: Path) -> Path:
    files = {
        "README.md": "A model benchmark.",
        "pyproject.toml": '[project]\nname = "mlip-arena"\nversion = "0.2.1"\n',
        "mlip_arena/tasks/README.md": "A Prefect task is one calculation on one structure.",
        "mlip_arena/tasks/registry.yaml": (
            "Homonuclear diatomics:\n  category: Fundamentals\n"
            "# Commented task:\n#   category: disabled\n"
        ),
        "mlip_arena/tasks/optimize.py": (
            "def task(fn):\n    return fn\n\n"
            "@task\n"
            "def run():\n    return None\n"
        ),
        "mlip_arena/tasks/eos.py": "def run():\n    return None\n",
        "mlip_arena/tasks/ev.py": "def run():\n    return None\n",
        "mlip_arena/tasks/md.py": "def run():\n    return None\n",
        "mlip_arena/tasks/phonon.py": "def run():\n    return None\n",
        "mlip_arena/tasks/neb.py": "def run():\n    return None\n",
        "mlip_arena/tasks/elasticity.py": "def run():\n    return None\n",
        "mlip_arena/models/registry.yaml": "Example model:\n  license: MIT\n",
        "benchmarks/submit.py": "def main():\n    return None\n",
        "serve/leaderboard.py": "def app():\n    return None\n",
        "benchmarks/result.parquet": (
            "version https://git-lfs.github.com/spec/v1\n"
            "oid sha256:abc\nsize 1\n"
        ),
        "tests/test_api.py": "def test_api():\n    assert True\n",
    }
    for relative, content in files.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return tmp_path


def test_fit_audit_does_not_relabel_model_workflows_as_agent_tasks(tmp_path: Path) -> None:
    source = _source_tree(tmp_path)
    result = AUDIT.audit_source(source, expected_commit=None)

    assert result["decision"] == "not_adaptable_as_faithful_harbor_agent_benchmark"
    assert result["native_harbor_agent_task_count"] == 0
    assert result["generated_harbor_task_count"] == 0
    assert result["curation_eligible"] is False
    assert result["rosters"]["current_leaderboard_pages"] == ["Homonuclear diatomics"]
    assert result["rosters"]["native_prefect_task_functions"] == [
        "mlip_arena/tasks/optimize.py::run"
    ]
    assert result["agent_task_files_found"] == {
        "instruction": [],
        "reference_solution": [],
        "task_config": [],
        "task_verifier": [],
    }
    assert result["git_lfs_pointer_count_in_checkout"] == 1
    assert "root" not in result["source"]


def test_fit_audit_records_pin_mismatch_as_false(tmp_path: Path) -> None:
    source = _source_tree(tmp_path)
    result = AUDIT.audit_source(source, expected_commit="expected-commit")
    assert result["source"]["commit"] is None
    assert result["source"]["commit_matches_pin"] is False


def test_committed_fit_receipt_matches_source_and_reports_zero_tasks() -> None:
    receipt = json.loads(
        (Path(__file__).parents[1] / "docs" / "mlip-arena" / "fit-audit.json").read_text()
    )
    assert receipt["source"]["commit"] == AUDIT.SOURCE_PIN
    assert receipt["source"]["commit_matches_pin"] is True
    assert receipt["native_harbor_agent_task_count"] == 0
    assert receipt["execution_status"] == "not_run"
