"""Standard-library-only deterministic generator for a source-grounded workflow variant."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


PACKAGE = Path(__file__).parent
TEMPLATE = PACKAGE / "task-template"
DATA = PACKAGE / "data" / "Ge-169.json"
TASK_ID = "mlearn-ge169-mace"
SOURCE_COMMIT = "60a378c4c486138004f5e7a338b8310170c349c6"
DATASET_SHA256 = "885473d1c3ec03cf6f08303a3072b204813ca7532f850cae1a53f7094ca0775d"
ROW_SHA256 = "2bed7c2f109a4ee59d627e77404d0ec042169e5c31f9a341b2c80ea84e753b6c"

SOURCE_HASHES = {
    "README.md": "69bd7f94aa0445e07b3fc1b2a723238d45577bdb6ccee1575f0174ab61ccc461",
    "LICENSE.rst": "83c519e315a2da6c78aa822989e896358a870ebb51246b3049f671eb84b6f16e",
    "chipsff/__init__.py": "51ef0ccf3b9370548d52065a79e0f566c57427647b2aca52b7424a17b7aaae71",
    "chipsff/calcs.py": "7a3671e0d22940680dca07d6a284d0addce764a6f97195c6b7373f3c2864b45e",
    "chipsff/mlearn_db_analyzer.py": "0728c2f6423d6bb476d4255527cc529e50610d5c9a429f724f6ae30249703971",
}
COPY_PATHS = tuple(SOURCE_HASHES)

OLD_STRESS_BLOCK = '''            # Convert DFT stresses from kBar to GPa
            dft_stresses_GPa = dft_stresses * 0.1  # kBar to GPa

            # Convert DFT stresses to full 3x3 tensors
            if dft_stresses_GPa.ndim == 1 and dft_stresses_GPa.size == 6:
                dft_stress_tensor = voigt_6_to_full_3x3_stress(
                    dft_stresses_GPa
                )
            else:
                self.log(
                    f"Skipping {jid}: DFT stresses not in expected format."
                )
                continue  # Skip structures with unexpected stress format
'''

NEW_STRESS_BLOCK = '''            # Convert DFT stresses from kBar to GPa
            dft_stresses_GPa = dft_stresses * 0.1  # kBar to GPa

            # Source compatibility repair: current MLearn v2 uses a full
            # 3x3 tensor; older pinned MLearn records use Voigt-6.
            if dft_stresses_GPa.shape == (3, 3):
                dft_stress_tensor = dft_stresses_GPa
            elif dft_stresses_GPa.ndim == 1 and dft_stresses_GPa.size == 6:
                dft_stress_tensor = voigt_6_to_full_3x3_stress(
                    dft_stresses_GPa
                )
            else:
                self.log(
                    f"Skipping {jid}: DFT stresses not in expected format."
                )
                continue  # Skip structures with unexpected stress format
'''


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ensure_source(source: Path) -> dict[str, str]:
    if not source.is_dir():
        raise FileNotFoundError(f"Pinned CHIPS-FF source directory not found: {source}")
    result = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    commit = result.stdout.strip()
    if commit != SOURCE_COMMIT:
        raise ValueError(f"Expected CHIPS-FF {SOURCE_COMMIT}, got {commit}")
    hashes = {}
    for rel, expected in SOURCE_HASHES.items():
        path = source / rel
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected regular pinned source file: {rel}")
        actual = sha256(path.read_bytes())
        if actual != expected:
            raise ValueError(f"Source hash mismatch for {rel}: {actual}")
        hashes[rel] = actual
    if list((source / "chipsff" / "mlearn_db_analyzer.py").read_text().split(OLD_STRESS_BLOCK)) == [
        (source / "chipsff" / "mlearn_db_analyzer.py").read_text()
    ]:
        raise ValueError("Expected stress-conversion block is absent")
    if (source / "chipsff" / "mlearn_db_analyzer.py").read_text().count(OLD_STRESS_BLOCK) != 1:
        raise ValueError("Expected exactly one source stress-conversion block")
    return hashes


def _copy_tree(source: Path, target: Path) -> None:
    if source.is_symlink():
        raise ValueError(f"Refusing symlink in adapter template: {source}")
    for path in sorted(source.rglob("*")):
        rel = path.relative_to(source)
        # Test imports can leave interpreter caches beside template modules.
        # They are not task inputs and would make generation order-dependent.
        if "__pycache__" in rel.parts or path.suffix == ".pyc":
            continue
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"Refusing symlink or special file: {rel}")
        dest = target / rel
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(path.read_bytes())


def _write_dataset_zip(row: dict, target: Path) -> str:
    payload = json.dumps([row], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        info = zipfile.ZipInfo("mlearn.json", date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o600 << 16
        archive.writestr(info, payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return sha256(target.read_bytes())


class Adapter:
    def __init__(self, output_dir, source_dir, limit=None, overwrite=False, task_ids=None, **kwargs):
        self.output_dir = Path(output_dir)
        self.source_dir = Path(source_dir)
        self.limit = limit
        self.overwrite = overwrite
        self.task_ids = task_ids

    def run(self) -> None:
        if self.limit is not None and self.limit < 0:
            raise ValueError("limit must be nonnegative")
        if self.task_ids is not None and set(self.task_ids) - {TASK_ID}:
            raise ValueError(f"Unknown derived task ID(s): {sorted(set(self.task_ids) - {TASK_ID})}")
        if self.limit == 0 or self.task_ids == []:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            return
        if self.limit not in (None, 1):
            raise ValueError("This derived workflow adapter has exactly one task")

        source = self.source_dir.resolve()
        output = self.output_dir.resolve()
        if source == output or source in output.parents or output in source.parents:
            raise ValueError("Source and output directories must not overlap")
        source_hashes = _ensure_source(source)
        row_bytes = DATA.read_bytes()
        if sha256(row_bytes) != ROW_SHA256:
            raise ValueError("Pinned Ge-169 input row hash mismatch")
        row = json.loads(row_bytes)
        if row.get("jid") != "Ge-169" or len(row.get("atoms", {}).get("elements", [])) != 12:
            raise ValueError("Pinned workflow row is not the expected 12-atom Ge-169 record")

        task_dir = self.output_dir / TASK_ID
        if task_dir.exists() and not self.overwrite:
            raise FileExistsError(task_dir)
        if task_dir.is_symlink():
            raise ValueError("Refusing to replace symlink task output")
        if task_dir.exists():
            shutil.rmtree(task_dir)
        task_dir.mkdir(parents=True)
        _copy_tree(TEMPLATE, task_dir)

        for rel in COPY_PATHS:
            dest = task_dir / "environment" / "source" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            source_bytes = (source / rel).read_bytes()
            if rel == "chipsff/mlearn_db_analyzer.py":
                original = source_bytes.decode("utf-8")
                if original.count(OLD_STRESS_BLOCK) != 1:
                    raise ValueError("Stress compatibility patch does not have one exact source anchor")
                source_bytes = original.replace(OLD_STRESS_BLOCK, NEW_STRESS_BLOCK, 1).encode("utf-8")
            dest.write_bytes(source_bytes)

        zip_sha = _write_dataset_zip(row, task_dir / "environment" / "data" / "mlearn.json.zip")
        reference = json.loads((PACKAGE / "data" / "reference_predictions.json").read_text())
        if reference.get("task_id") != TASK_ID or reference.get("dataset_archive_sha256") != DATASET_SHA256:
            raise ValueError("Reference predictions do not match the pinned workflow contract")
        if reference.get("dataset_record_sha256") != ROW_SHA256:
            raise ValueError("Reference predictions do not match the pinned Ge-169 row")
        (task_dir / "tests" / "reference_predictions.json").write_text(
            json.dumps(reference, sort_keys=True, indent=2) + "\n"
        )

        manifest = {
            "adapter_schema": 1,
            "task_id": TASK_ID,
            "source_native_task": False,
            "source_parity": False,
            "curation_eligible": False,
            "workflow_variant": "single-record MLearn v2 Ge-169 / CHIPS-FF MACE-MP-0 medium force and stress inference",
            "upstream_commit": SOURCE_COMMIT,
            "upstream_file_sha256": source_hashes,
            "source_patch": {
                "id": "chipsff-mlearn-v2-full-stress-kbar-shape-acceptance-v1",
                "file": "chipsff/mlearn_db_analyzer.py",
                "reason": "Pinned source accepts only Voigt-6 DFT stress, while current Figshare MLearn v2 records provide a full 3x3 stress tensor in kbar.",
                "behavior": "Accept 3x3 kbar stress tensors and retain the existing Voigt-6 path; convert both by the existing 0.1 kbar-to-GPa factor.",
                "patched_file_sha256": sha256((task_dir / "environment" / "source" / "chipsff/mlearn_db_analyzer.py").read_bytes()),
            },
            "data": {
                "doi": "10.6084/m9.figshare.22721047.v2",
                "article_file_id": 40424156,
                "archive_sha256": DATASET_SHA256,
                "record_id": "Ge-169",
                "record_sha256": ROW_SHA256,
                "task_input_zip_sha256": zip_sha,
                "license": "CC BY 4.0",
                "attribution": "JARVIS MLearn dataset, Figshare article 22721047 version 2; see task environment/data/ATTRIBUTION.md.",
            },
            "model": {
                "name": "MACE-MP-0 medium",
                "version": "mace-torch==0.3.14",
                "checkpoint_sha256": "01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845",
                "checkpoint_license": "MIT",
            },
        }
        (task_dir / "adaptation.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
        (task_dir / "task.toml").write_text(
            (task_dir / "task.toml").read_text().replace("__TASK_NAME__", TASK_ID)
        )
        (task_dir / "instruction.md").write_text(
            (task_dir / "instruction.md").read_text().replace("__TASK_ID__", TASK_ID)
        )
