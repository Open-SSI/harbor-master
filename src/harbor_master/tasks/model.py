"""A task and its content digest."""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ScoreContract:
    """A task-authored success rule for a continuous Harbor reward channel."""

    primary_reward: str
    pass_threshold: float


def score_contract(meta: dict) -> ScoreContract | None:
    """Read and validate the opt-in Harbor-Master score rule from task.toml metadata.

    Tasks without this table keep the existing binary/full-reward and best-frontier-score behavior.
    """
    metadata = meta.get("metadata", {})
    if not isinstance(metadata, dict):
        raise ValueError("task metadata must be a table")
    if "harbor_master" not in metadata:
        return None
    raw = metadata["harbor_master"]
    if not isinstance(raw, dict):
        raise ValueError("metadata.harbor_master must be a table")
    unknown = set(raw) - {"primary_reward", "pass_threshold"}
    if unknown:
        raise ValueError("metadata.harbor_master has unknown field(s): " + ", ".join(sorted(unknown)))
    if "pass_threshold" not in raw:
        raise ValueError("metadata.harbor_master.pass_threshold is required")
    key = raw.get("primary_reward", "reward")
    if not isinstance(key, str) or not key or key != key.strip():
        raise ValueError("metadata.harbor_master.primary_reward must be a non-empty reward channel name")
    threshold = raw["pass_threshold"]
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("metadata.harbor_master.pass_threshold must be a finite number")
    try:
        threshold = float(threshold)
    except (OverflowError, TypeError, ValueError):
        raise ValueError("metadata.harbor_master.pass_threshold must be a finite number") from None
    if not math.isfinite(threshold):
        raise ValueError("metadata.harbor_master.pass_threshold must be a finite number")
    return ScoreContract(key, threshold)

@dataclass
class Task:
    task_id: str            # "<benchmark>/<name>", stable for the life of the task
    benchmark: str
    name: str
    path: Path
    digest: str             # content digest of the task directory; a repair produces a new one
    instruction: str = ""
    meta: dict = field(default_factory=dict)
    has_solution: bool = False
    has_tests: bool = False
    harbor_format: bool = True
    subarea: str = "general"
    origin_digest: str = ""

    def __post_init__(self) -> None:
        self.origin_digest = self.origin_digest or self.digest


HOST_VARIABLE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)")
ENV_FILE = re.compile(r"^\s*env_file\s*:", re.M)


def data_gb(path: Path) -> float | None:
    """The input data a task's image brings in, in GB, as its task.toml says ([metadata] data_mb). None when it does not say."""
    import tomllib
    try:
        value = tomllib.loads((path / "task.toml").read_text()).get("metadata", {}).get("data_mb")
        return float(value) / 1024 if value is not None else None
    except (OSError, ValueError, TypeError, tomllib.TOMLDecodeError):
        return None


def needs_from_host(path: Path) -> list[str]:
    """What a task reads from the machine it is run on, rather than ships: an env file its compose file loads, or a
    variable from the host in its task.toml or compose file (Compose's own aside). Such a task needs credentials or
    files that the person running it must supply, such as a token for a gated dataset: anyone else cannot run it as it
    is, so it is not public. [] when it needs nothing."""
    files = [path / "task.toml", *sorted((path / "environment").glob("*compose*.y*ml"))]
    found: set[str] = set()
    for f in files:
        try:
            text = f.read_text(errors="replace")
        except OSError:
            continue
        text = "\n".join(line.split("#", 1)[0] for line in text.splitlines())      # what comments mention does not count
        found |= {v for v in HOST_VARIABLE.findall(text) if not v.startswith("COMPOSE_")}
        if ENV_FILE.search(text):
            found.add(f"the env file {f.name} loads")
    return sorted(found)


def digest_dir(path: Path) -> str:
    """Content digest of a directory.

    TODO: switch to Harbor's own task digest, so that IDs do not change at release
    (DESIGN.md Section 7). This stand-in hashes relative paths and file contents.
    """
    h = hashlib.sha256()
    for f in sorted(p for p in path.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        h.update(str(f.relative_to(path)).encode())
        h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()
