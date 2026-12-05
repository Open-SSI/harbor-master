#!/usr/bin/env python3
"""Build reproducible, runner-only copies of the two frozen Harbor tasks."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_ROOT = ROOT / ".work/benchmark-pilot/runner-tasks-v2"
NODE_IMAGE = (
    "node:22-slim@sha256:"
    "dbfc182a6fa77abdfded8170166d26879e4ed30401683c2e46f1acd5ba55805d"
)
AGENT_PACKAGES = [
    "@qwen-code/qwen-code@0.29.2",
    "@openai/codex@0.163.0",
]
TASKS = {
    "chipsff-ge169": Path("tasks/chipsff/mlearn-ge169-mace"),
    "mlip-arena-cu2": Path("tasks/mlip-arena/homonuclear-cu2-mace-mp"),
}
MANIFEST = Path("docs/benchmark-pilot/runner-overlay-manifest-v2.json")


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_files(path: Path) -> list[Path]:
    return sorted(item for item in path.rglob("*") if item.is_file())


def tree_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    for item in tree_files(path):
        relative = item.relative_to(path).as_posix().encode()
        raw = item.read_bytes()
        digest.update(relative + b"\0")
        digest.update(str(len(raw)).encode() + b"\0")
        digest.update(hashlib.sha256(raw).digest())
    return digest.hexdigest()


def core_file_hashes(path: Path) -> dict[str, str]:
    return {
        item.relative_to(path).as_posix(): file_sha256(item)
        for item in tree_files(path)
        if item.relative_to(path).as_posix() != "environment/Dockerfile"
    }


def overlay_dockerfile(source: str) -> str:
    lines = source.splitlines()
    base_index = next(
        (index for index, line in enumerate(lines) if line.strip().startswith("FROM ")),
        None,
    )
    if base_index is None:
        raise ValueError("Task Dockerfile has no FROM instruction")
    tool_stage = [
        f"FROM {NODE_IMAGE} AS harbor_pilot_agent_tools",
        "RUN npm install --global --no-audit --no-fund " + " ".join(AGENT_PACKAGES),
        "",
    ]
    install = [
        "COPY --from=harbor_pilot_agent_tools /usr/local/bin/node /usr/local/bin/node",
        "COPY --from=harbor_pilot_agent_tools /usr/local/lib/node_modules /usr/local/lib/node_modules",
        "RUN ln -s ../lib/node_modules/@qwen-code/qwen-code/cli-entry.js /usr/local/bin/qwen && ln -s ../lib/node_modules/@openai/codex/bin/codex.js /usr/local/bin/codex",
        "RUN mkdir -p /root/.nvm && printf '# Node is installed in /usr/local/bin\\n' > /root/.nvm/nvm.sh",
    ]
    output = lines[:base_index] + tool_stage + lines[base_index : base_index + 1] + install + lines[base_index + 1 :]
    return "\n".join(output) + "\n"


def source_revision() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()


def main() -> None:
    if OUTPUT_ROOT.exists():
        raise FileExistsError(
            f"Refusing to overwrite generated task copies: {OUTPUT_ROOT}"
        )
    OUTPUT_ROOT.mkdir(parents=True)
    tasks_manifest: list[dict[str, object]] = []
    for task_id, source_relative in TASKS.items():
        source = ROOT / source_relative
        destination = OUTPUT_ROOT / task_id
        if not source.is_dir():
            raise FileNotFoundError(source)
        shutil.copytree(source, destination)
        original_dockerfile = source / "environment/Dockerfile"
        destination_dockerfile = destination / "environment/Dockerfile"
        destination_dockerfile.write_text(
            overlay_dockerfile(original_dockerfile.read_text())
        )
        source_core = core_file_hashes(source)
        overlay_core = core_file_hashes(destination)
        if source_core != overlay_core:
            raise ValueError(f"Non-Docker task files changed for {task_id}")
        tasks_manifest.append(
            {
                "task_id": task_id,
                "source_path": source_relative.as_posix(),
                "overlay_path": destination.relative_to(ROOT).as_posix(),
                "source_tree_sha256": tree_sha256(source),
                "overlay_tree_sha256": tree_sha256(destination),
                "source_dockerfile_sha256": file_sha256(original_dockerfile),
                "overlay_dockerfile_sha256": file_sha256(destination_dockerfile),
                "non_docker_files_byte_identical": True,
                "non_docker_file_count": len(source_core),
            }
        )
    manifest = {
        "schema_version": 1,
        "overlay_version": "v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_revision": source_revision(),
        "node_image": NODE_IMAGE,
        "agent_packages": AGENT_PACKAGES,
        "runtime_network_mode": "unchanged from source task.toml",
        "task_copies": tasks_manifest,
    }
    output = ROOT / MANIFEST
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"generated {len(tasks_manifest)} runner-only task copies under {OUTPUT_ROOT}")
    print(f"wrote {MANIFEST}")


if __name__ == "__main__":
    main()
