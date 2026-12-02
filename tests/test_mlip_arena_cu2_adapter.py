"""Adapter-structure tests use tiny source fixtures, not synthetic science results."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

import pytest
from harbor.models.task.config import TaskConfig
from harbor_master.tasks import adapter as native
from harbor_master.tasks.model import digest_dir


ROOT = Path(__file__).resolve().parents[1]
ADAPTER_DIR = ROOT / "adapters/mlip-arena-cu2"
MODULE_PATH = ADAPTER_DIR / "src/mlip_arena_cu2/adapter.py"
spec = importlib.util.spec_from_file_location("mlip_arena_cu2_adapter_test", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
Adapter = module.Adapter


def write(root: Path, relative: str, payload: bytes) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


@pytest.fixture
def pinned_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    source = tmp_path / "source"
    source.mkdir()
    monkeypatch.setattr(module, "SOURCE_COMMIT", "a" * 40)
    source_files = {
        "mlip_arena/flows/diatomics.py": b"source workflow fixture\n",
        "mlip_arena/models/registry.yaml": b"source registry fixture\n",
        "mlip_arena/models/externals/mace-mp.py": b"source wrapper fixture\n",
        "serve/ranks/homonuclear-diatomics.py": b"source rank fixture\n",
        "pyproject.toml": b"source metadata fixture\n",
        "requirements.txt": b"source requirements fixture\n",
    }
    monkeypatch.setattr(
        module,
        "SOURCE_FILES",
        {key: hashlib.sha256(value).hexdigest() for key, value in source_files.items()},
    )
    (source / ".hm-pinned").write_text("a" * 40 + "\n")
    for relative, payload in source_files.items():
        write(source, relative, payload)
    return source


def test_standard_structure_determinism_and_harbor_schema(pinned_source: Path, tmp_path: Path):
    assert native.structure(ADAPTER_DIR) == []
    first = Adapter(tmp_path / "first", pinned_source).run()
    second = Adapter(tmp_path / "second", pinned_source).run()
    assert digest_dir(first) == digest_dir(second)
    problems, notes = native.inspect(first.parent, expected=1)
    assert problems == []
    assert notes == []
    assert list(native.digests(first.parent)) == [module.TASK_ID]
    config = TaskConfig.model_validate_toml((first / "task.toml").read_text())
    assert config.metadata["upstream_parity_established"] is False
    assert config.metadata["production_ready"] is False
    receipt = json.loads((first / "adaptation.json").read_text())
    assert receipt["source"]["commit"] == "a" * 40
    assert receipt["upstream_parity_established"] is False
    assert (first / "tests/verify.py").is_file()
    assert (first / "solution/solve.py").is_file()


def test_generator_fails_closed_on_source_pin_and_hash_mismatch(pinned_source: Path, tmp_path: Path):
    (pinned_source / ".hm-pinned").write_text("b" * 40 + "\n")
    with pytest.raises(ValueError, match="commit mismatch"):
        Adapter(tmp_path / "tasks", pinned_source).run()
    (pinned_source / ".hm-pinned").write_text("a" * 40 + "\n")
    (pinned_source / "mlip_arena/flows/diatomics.py").write_text("tampered\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        Adapter(tmp_path / "tasks", pinned_source).run()
    assert not (tmp_path / "tasks").exists()


def test_task_selection_overwrite_and_source_preservation(pinned_source: Path, tmp_path: Path):
    before = digest_dir(pinned_source)
    target = Adapter(tmp_path / "tasks", pinned_source, task_ids=[module.TASK_ID]).run()
    saved = digest_dir(target)
    assert digest_dir(pinned_source) == before
    with pytest.raises(FileExistsError):
        Adapter(tmp_path / "tasks", pinned_source).run()
    refreshed = Adapter(tmp_path / "tasks", pinned_source, overwrite=True).run()
    assert digest_dir(refreshed) == saved
    with pytest.raises(ValueError, match="unknown task IDs"):
        Adapter(tmp_path / "bad", pinned_source, task_ids=["not-a-task"]).run()


def test_generated_task_does_not_put_verifier_or_oracle_in_solver_image(pinned_source: Path, tmp_path: Path):
    task = Adapter(tmp_path / "tasks", pinned_source).run()
    image_files = [p for p in (task / "environment").rglob("*") if p.is_file()]
    image_bytes = b"\n".join(p.read_bytes() for p in image_files)
    assert b"tests/verify.py" not in image_bytes
    assert b"metrics.json" in (task / "instruction.md").read_bytes()
    assert (task / "tests/verify.py").is_file()
    assert (task / "solution/solve.py").is_file()
