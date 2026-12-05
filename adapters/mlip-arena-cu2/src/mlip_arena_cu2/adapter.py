"""Generate one deterministic task from an exact MLIP Arena source checkout."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path


TASK_ID = "mlip-arena-homonuclear-cu2-mace-mp"
TASK_NAME = "mlip-arena/homonuclear-cu2-mace-mp"
SOURCE_COMMIT = "6239aea513c494aeab237fc96ef133b9b1cc204f"
SOURCE_FILES = {
    "mlip_arena/flows/diatomics.py": "5d988166dded541015085539704f5254921b288d0d79ae4d704d99ae672707aa",
    "mlip_arena/models/registry.yaml": "25e6432212fa26054c48b9274510c34c02ac09d2d5c6eae99cf164774ce267e5",
    "mlip_arena/models/externals/mace-mp.py": "7e40d2bef402e81ab891828565f55218c260b3727747ff510910ac8d4de45a0d",
    "serve/ranks/homonuclear-diatomics.py": "b126549a3c7ec5e5689777a220ea31ca07d5905c3aa9ae4a6c39960aa8896684",
    "pyproject.toml": "7e0ec15106f51738c9fb864cce1fe75b8fc55ca40398dc1560a4c776c07b97fb",
    "requirements.txt": "1e83bccb319debeba94fffe5765b2d9dec04baedd917fdccc6cd9572f1da1738",
}
TEMPLATE = Path(__file__).parent / "task-template"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _source_commit(source: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        pin = source / ".hm-pinned"
        if pin.is_file() and not pin.is_symlink():
            return pin.read_text().strip()
        raise ValueError("source must be the pinned Git checkout or have a .hm-pinned marker") from error


def _validate_source(source: Path) -> dict[str, str]:
    if source.is_symlink() or not source.is_dir():
        raise ValueError("source-dir must be a real directory")
    actual_commit = _source_commit(source)
    if actual_commit != SOURCE_COMMIT:
        raise ValueError(f"source commit mismatch: expected {SOURCE_COMMIT}, got {actual_commit}")
    checked = {}
    for relative, expected in SOURCE_FILES.items():
        path = source / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"missing or unsafe pinned source file: {relative}")
        actual = _sha256(path)
        if actual != expected:
            raise ValueError(f"source hash mismatch for {relative}: expected {expected}, got {actual}")
        checked[relative] = actual
    return checked


def _copy_template(source: Path, target: Path) -> None:
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"template contains an unsafe path: {relative}")
        destination = target / relative
        if path.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(path.read_bytes())
            destination.chmod(path.stat().st_mode & 0o777)


class Adapter:
    def __init__(self, output_dir, source_dir, limit=None, overwrite=False, task_ids=None):
        self.output_dir = Path(output_dir)
        self.source_dir = Path(source_dir)
        self.limit = limit
        self.overwrite = overwrite
        self.task_ids = task_ids

    def run(self) -> Path:
        if self.limit is not None and self.limit < 0:
            raise ValueError("limit must be nonnegative")
        if self.limit == 0:
            return self.output_dir
        if self.task_ids is not None and set(self.task_ids) != {TASK_ID}:
            unknown = sorted(set(self.task_ids) - {TASK_ID})
            if unknown:
                raise ValueError(f"unknown task IDs: {unknown}")
        source = self.source_dir.resolve()
        output = self.output_dir.resolve()
        if source == output or source in output.parents or output in source.parents:
            raise ValueError("source-dir and output-dir must not overlap")
        checked = _validate_source(source)
        task = self.output_dir / TASK_ID
        if task.exists() and not self.overwrite:
            raise FileExistsError(task)
        if task.is_symlink():
            raise ValueError("output task path must not be a symlink")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        if task.exists():
            shutil.rmtree(task)
        task.mkdir()
        _copy_template(TEMPLATE, task)
        receipt = {
            "schema_version": 1,
            "task_id": TASK_ID,
            "task_name": TASK_NAME,
            "evaluation_status": "bounded-derived-workflow-variant",
            "production_ready": False,
            "curation_eligible": False,
            "upstream_parity_established": False,
            "estimand_change": "single-agent reproduction of one pinned Cu2 curve, not MLIP model ranking or model-to-DFT accuracy",
            "source": {
                "url": "https://github.com/atomind-ai/mlip-arena",
                "commit": SOURCE_COMMIT,
                "sha256": checked,
                "code_license": "Apache-2.0",
            },
            "model": {
                "name": "MACE-MP(M)",
                "checkpoint_url": "https://github.com/ACEsuit/mace-foundations/releases/download/mace_mp_0/2023-12-03-mace-128-L1_epoch-199.model",
                "checkpoint_sha256": "01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845",
                "license": "MIT per pinned MLIP Arena model registry",
            },
            "native_output": ["CuCu.extxyz", "metrics.json"],
            "runtime_references": {
                "workflow": "mlip_arena/flows/diatomics.py::homonuclear_diatomic",
                "curve_metrics": "mlip_arena/flows/diatomics.py::analyze",
                "rank_aggregation": "serve/ranks/homonuclear-diatomics.py::get_table",
            },
        }
        (task / "adaptation.json").write_text(json.dumps(receipt, indent=2) + "\n")
        return task
