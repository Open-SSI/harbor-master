"""Focused regression tests for the derived CHIPS-FF Harbor workflow adapter."""

import csv
import importlib.util
import json
import sys
import zipfile
from types import SimpleNamespace
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
ADAPTER_PACKAGE = ROOT / "adapters" / "chipsff" / "src"
sys.path.insert(0, str(ADAPTER_PACKAGE))
from chipsff import adapter as adapter_module  # noqa: E402
from chipsff.adapter import Adapter, TASK_ID  # noqa: E402


TEMPLATE_TESTS = ADAPTER_PACKAGE / "chipsff" / "task-template" / "tests"
_spec = importlib.util.spec_from_file_location("chipsff_verifier", TEMPLATE_TESTS / "verify_submission.py")
verifier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verifier)


@pytest.fixture
def pinned_source(tmp_path, monkeypatch):
    """A tiny pinned source tree keeps adapter tests independent of ignored checkouts."""
    source = tmp_path / "chipsff-source"
    (source / "chipsff").mkdir(parents=True)
    files = {
        "README.md": b"fixture CHIPS-FF source\n",
        "LICENSE.rst": b"fixture source license notice\n",
        "chipsff/__init__.py": b"__version__ = 'fixture'\n",
        "chipsff/calcs.py": b"# fixture calculator source\n",
        "chipsff/mlearn_db_analyzer.py": adapter_module.OLD_STRESS_BLOCK.encode(),
    }
    for relative, content in files.items():
        (source / relative).write_bytes(content)
    expected_hashes = {relative: adapter_module.sha256(content) for relative, content in files.items()}
    monkeypatch.setattr(adapter_module, "SOURCE_COMMIT", "fixture-commit")
    monkeypatch.setattr(adapter_module, "SOURCE_HASHES", expected_hashes)

    def fake_git_rev_parse(command, **_kwargs):
        assert command[-2:] == ["rev-parse", "HEAD"]
        return SimpleNamespace(stdout="fixture-commit\n")

    monkeypatch.setattr(adapter_module.subprocess, "run", fake_git_rev_parse)
    return source


@pytest.fixture
def generated_task(tmp_path, pinned_source):
    out = tmp_path / "generated"
    Adapter(out, pinned_source, overwrite=True).run()
    return out / TASK_ID


def _digest_tree(root):
    return {
        path.relative_to(root).as_posix(): __import__("hashlib").sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def test_adapter_is_deterministic_and_keeps_parity_boundary(tmp_path, generated_task, pinned_source):
    assert not any(
        "__pycache__" in path.parts or path.suffix == ".pyc"
        for path in generated_task.rglob("*")
    )
    original_source = pinned_source / "chipsff" / "mlearn_db_analyzer.py"
    original_hash = adapter_module.sha256(original_source.read_bytes())
    second = tmp_path / "second"
    Adapter(second, pinned_source, overwrite=True).run()
    assert adapter_module.sha256(original_source.read_bytes()) == original_hash
    assert _digest_tree(generated_task) == _digest_tree(second / TASK_ID)
    manifest = json.loads((generated_task / "adaptation.json").read_text())
    assert manifest["source_native_task"] is False
    assert manifest["source_parity"] is False
    assert manifest["curation_eligible"] is False
    patched = (generated_task / "environment" / "source" / "chipsff" / "mlearn_db_analyzer.py").read_text()
    assert "if dft_stresses_GPa.shape == (3, 3):" in patched
    assert "elif dft_stresses_GPa.ndim == 1 and dft_stresses_GPa.size == 6:" in patched
    original_text = original_source.read_text()
    assert adapter_module.OLD_STRESS_BLOCK in original_text
    assert "if dft_stresses_GPa.shape == (3, 3):" not in original_text


def test_adapter_rejects_modified_pinned_source(tmp_path, pinned_source):
    path = pinned_source / "chipsff" / "calcs.py"
    path.write_text(path.read_text() + "\n# changed\n")
    with pytest.raises(ValueError, match="Source hash mismatch"):
        Adapter(tmp_path / "out", pinned_source, overwrite=True).run()


def _zip_csv(path, row):
    csv_name = path.name.removesuffix(".zip")
    temp = path.parent / csv_name
    with temp.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id", "target", "prediction"])
        writer.writeheader()
        writer.writerow(row)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(temp, arcname=csv_name)
    temp.unlink()


def test_verifier_accepts_pinned_source_outputs_and_rejects_noop(generated_task, tmp_path):
    reference_path = generated_task / "tests" / "reference_predictions.json"
    reference = json.loads(reference_path.read_text())
    dataset = generated_task / "environment" / "data" / "mlearn.json.zip"
    with zipfile.ZipFile(dataset) as archive:
        record = json.loads(archive.read("mlearn.json"))[0]
    target_forces = [str(value) for vector in record["forces"] for value in vector]
    target_stresses = [str(float(value) * 0.1) for vector in record["stresses"] for value in vector]
    prediction_forces = [str(value) for vector in reference["forces_prediction_eV_per_A"] for value in vector]
    prediction_stresses = [str(value) for value in reference["stress_prediction_gpa_flat_row_major"]]
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    _zip_csv(artifacts / verifier.FORCE_ZIP, {
        "id": "Ge-169", "target": ";".join(target_forces), "prediction": ";".join(prediction_forces)
    })
    _zip_csv(artifacts / verifier.STRESS_ZIP, {
        "id": "Ge-169", "target": ";".join(target_stresses), "prediction": ";".join(prediction_stresses)
    })
    (artifacts / verifier.JOB_INFO).write_text(json.dumps({
        "calculator_type": "mace", "mlearn_elements": ["Ge"],
        "forces_mae_Ge": reference["source_metrics"]["forces_mae_eV_per_A"],
        "stresses_mae_Ge": reference["source_metrics"]["stress_mae_GPa"],
    }))
    result = verifier.evaluate(artifacts, reference_path, dataset)
    assert result["status"] == "pass"
    assert result["force_components"] == 36
    assert result["stress_components"] == 9
    assert result["single_structure_only"] is True

    with pytest.raises(verifier.InvalidSubmission, match="Missing required output"):
        verifier.evaluate(tmp_path / "empty", reference_path, dataset)


def test_verifier_rejects_a_wrong_prediction(generated_task, tmp_path):
    reference_path = generated_task / "tests" / "reference_predictions.json"
    reference = json.loads(reference_path.read_text())
    dataset = generated_task / "environment" / "data" / "mlearn.json.zip"
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    _zip_csv(artifacts / verifier.FORCE_ZIP, {
        "id": "Ge-169", "target": "0;0;0", "prediction": "1;1;1"
    })
    with pytest.raises(verifier.InvalidSubmission):
        verifier.evaluate(artifacts, reference_path, dataset)


def test_verifier_rejects_a_malformed_zip(generated_task, tmp_path):
    reference_path = generated_task / "tests" / "reference_predictions.json"
    dataset = generated_task / "environment" / "data" / "mlearn.json.zip"
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / verifier.FORCE_ZIP).write_bytes(b"this is not a ZIP archive")
    with pytest.raises(verifier.InvalidSubmission, match="Cannot read"):
        verifier.evaluate(artifacts, reference_path, dataset)


def test_verifier_tolerance_boundary_is_inclusive():
    verifier._assert_close([0.25], [0.0], abs_tol=0.25, label="boundary")
    with pytest.raises(verifier.InvalidSubmission, match="differs"):
        verifier._assert_close([0.250001], [0.0], abs_tol=0.25, label="outside boundary")
