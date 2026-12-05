#!/usr/bin/env python3
"""Hash the tracked derived task and optionally compare it with adapter output."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[3]
DEFAULT_TASK = REPO / "tasks/chipsff/mlearn-ge169-mace"


def tree(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }


def tree_digest(files: dict[str, str]) -> str:
    payload = "".join(f"{path}\0{digest}\n" for path, digest in sorted(files.items()))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-dir", type=Path, default=DEFAULT_TASK)
    parser.add_argument("--regenerated-task", type=Path)
    args = parser.parse_args()
    task = args.task_dir.resolve()
    files = tree(task)
    report = {
        "schema_version": "1.0",
        "task_id": "mlearn-ge169-mace",
        "task_directory": "tasks/chipsff/mlearn-ge169-mace",
        "file_count": len(files),
        "tree_sha256": tree_digest(files),
        "files": files,
    }
    if args.regenerated_task:
        regenerated = tree(args.regenerated_task.resolve())
        report["adapter_regeneration"] = {
            "compared_task_directory": "generated/mlearn-ge169-mace",
            "tracked_task_matches_generated_output": regenerated == files,
            "generated_tree_sha256": tree_digest(regenerated),
        }
        if regenerated != files:
            raise SystemExit("tracked task differs from regenerated adapter output")
    output = Path(__file__).with_name("task_tree_manifest.json")
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"file_count": len(files), "tree_sha256": report["tree_sha256"],
                      "adapter_regeneration": report.get("adapter_regeneration")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
