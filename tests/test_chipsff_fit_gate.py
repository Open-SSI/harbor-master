import csv
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "docs/chipsff/validate_evidence.py"
SPEC = importlib.util.spec_from_file_location("chipsff_validate_evidence", VALIDATOR_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def test_chipsff_inventory_keeps_source_fit_gate_closed():
    contract = json.loads((ROOT / "docs/chipsff/adaptation_contract.json").read_text())
    with (ROOT / "docs/chipsff/task_map.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert contract["native_agent_task_count"] == 0
    assert contract["decision"]["generate_harbor_tasks"] is False
    assert contract["decision"]["task_count"] == 0
    assert len(rows) == 14
    assert sum(row["identity_type"] == "exact leaderboard URL slug" for row in rows) == 10
    assert VALIDATOR.check_fit_gate(contract, rows) == []


def test_chipsff_source_hash_checker_detects_wrong_or_missing_files(tmp_path):
    source = tmp_path / "upstream"
    source.mkdir()
    file_path = source / "README.md"
    file_path.write_text("pinned source", encoding="utf-8")
    digest = VALIDATOR.sha256(file_path)

    assert VALIDATOR.check_source_hashes(source, {"README.md": digest}) == {"README.md": "pass"}
    assert VALIDATOR.check_source_hashes(source, {"README.md": "0" * 64}) == {"README.md": "mismatch"}
    assert VALIDATOR.check_source_hashes(source, {"LICENSE.rst": "0" * 64}) == {"LICENSE.rst": "missing"}


def test_final_composite_figure_retains_every_model_label():
    problems, inventory = VALIDATOR.validate_figures(ROOT / "docs/chipsff")

    assert problems == []
    assert inventory["output_count"] == 9
