"""Running a task through Harbor: the reference solution, a no-op, a mutant, or an agent.

Each run is one `harbor run` job in Docker. The result comes from the trial's own
result.json, including the agent version that actually ran and Harbor's task checksum.
"""
from __future__ import annotations

import asyncio
import contextlib
import hashlib
import io
import json
import math
import os
from functools import lru_cache
import re
import shutil
import sys
import tarfile
import time
import tomllib
import uuid
from datetime import datetime
from pathlib import Path

from dataclasses import dataclass
from typing import Awaitable, Callable

from ..core import keys, prices
from ..tasks.model import ScoreContract, score_contract
from .base import TaskDropped, TrialResult

WHY = re.compile(r"error|denied|failed to solve|not found|no such|cannot|could not|unable|missing|undefined|no module|timed? ?out|killed|exit code|return code", re.I)


def explain(err: dict | None, limit: int = 1200) -> str:
    """What went wrong in a Harbor trial, said so that a person or a model can act on it: the exception's type, its first
    line, and the lines further down that name the cause, such as Docker's "pull access denied". Harbor's own message
    puts the whole command line first, and a plain cut at a few hundred characters keeps only that."""
    if not err:
        return ""
    message = str(err.get("exception_message") or "")
    lines = [line.strip() for line in message.splitlines() if line.strip()]
    first = lines[0].split(" Command: ")[0] if lines else ""        # the command line itself says nothing about the cause
    head = first[:160] + ("..." if len(first) > 160 else "")
    causes = list(dict.fromkeys(line[:240] for line in lines[1:] if WHY.search(line) and not line.startswith("Command:")))
    shown = causes if len(causes) <= 5 else [*causes[:3], "...", *causes[-2:]]     # the first error says why; the last says where
    text = f"{err.get('exception_type', 'Error')}: {head}" + (" | " + " | ".join(shown) if shown else "")
    return text[:limit]


def graded(err: dict | None) -> bool:
    """Whether Harbor still graded the agent's work after this ending, so that its reward stands: the agent ran out of
    time or of context, exited non-zero, or refused, as Harbor's own error policy says. Not an infrastructure failure."""
    if not err:
        return False
    try:
        from harbor.models.trial.error_policy import ERROR_POLICIES
    except ImportError:
        return err.get("exception_type") == "AgentTimeoutError"
    policy = ERROR_POLICIES.get(str(err.get("exception_type") or ""))
    return bool(policy and policy.should_grade and policy.has_valid_reward)


def binary() -> str:
    """The `harbor` command that was installed with Harbor-Master, as its dependency. An older one that
    happens to be on the PATH is used only when that one is missing."""
    beside = Path(sys.executable).parent / "harbor"
    return str(beside) if beside.is_file() else "harbor"


def _seconds(span: dict | None) -> float:
    if not span or not span.get("started_at") or not span.get("finished_at"):
        return 0.0
    f = lambda t: datetime.fromisoformat(t.replace("Z", "+00:00"))  # noqa: E731
    return (f(span["finished_at"]) - f(span["started_at"])).total_seconds()


def _task_score_contract(task_dir: Path) -> ScoreContract | None:
    """The optional score rule in the pinned task's metadata, if its task.toml can be read."""
    try:
        raw = (task_dir / "task.toml").read_text()
        meta = tomllib.loads(raw)
    except (OSError, tomllib.TOMLDecodeError):
        return None              # Harbor itself reports a missing or malformed task.toml
    return score_contract(meta)


def scored_rewards(verifier_result: dict, contract: ScoreContract | None = None) -> tuple[dict[str, float], str, float, float | None, bool, str]:
    """Extract Harbor's full reward map and derive the task's pass result, if it has a score contract."""
    key = contract.primary_reward if contract else "reward"
    threshold = contract.pass_threshold if contract else None
    if not isinstance(verifier_result, dict):
        return {}, key, 0.0, threshold, False, "Harbor verifier result must be a map"
    raw = verifier_result.get("rewards")
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        return {}, key, 0.0, threshold, False, "Harbor verifier rewards must be a map of named numeric channels"
    channels: dict[str, float] = {}
    for name, value in raw.items():
        if not isinstance(name, str) or not name:
            return {}, key, 0.0, threshold, False, "Harbor verifier reward channel names must be non-empty strings"
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return {}, key, 0.0, threshold, False, f"Harbor reward channel {name!r} is not a finite number"
        try:
            value = float(value)
        except (OverflowError, TypeError, ValueError):
            return {}, key, 0.0, threshold, False, f"Harbor reward channel {name!r} is not a finite number"
        if not math.isfinite(value):
            return {}, key, 0.0, threshold, False, f"Harbor reward channel {name!r} is not a finite number"
        channels[name] = value
    if contract and key not in channels:
        return channels, key, 0.0, threshold, False, f"Harbor verifier did not emit configured reward channel {key!r}"
    reward = channels.get(key, 0.0)
    limit = threshold if threshold is not None else 1.0
    return channels, key, reward, threshold, reward >= limit - 1e-9, ""


def own_limit(task_dir: Path, section: str, key: str = "timeout_sec", default: float = 0.0) -> float:
    """A time limit the task itself sets, in seconds, such as [agent] timeout_sec. `default` when it sets none."""
    try:
        return float(tomllib.loads((task_dir / "task.toml").read_text()).get(section, {}).get(key) or default)
    except (OSError, ValueError, tomllib.TOMLDecodeError):
        return default


def agent_limit(task_dir: Path) -> float:
    """The agent time limit the task itself sets, in seconds. 0 when it sets none."""
    return own_limit(task_dir, "agent")


HARBOR_BUILD_DEFAULT = 600.0        # what Harbor allows for building an environment when the task names nothing


async def _stop(proc: asyncio.subprocess.Process, grace: float = 30.0) -> None:
    """End a Harbor job that is no longer wanted. It is interrupted first, as ctrl+c would, so that Harbor
    can stop the containers it started. Only if it does not go in time is it killed."""
    import contextlib
    import signal
    with contextlib.suppress(ProcessLookupError):
        proc.send_signal(signal.SIGINT)
    try:
        await asyncio.wait_for(proc.wait(), grace)
    except (asyncio.TimeoutError, asyncio.CancelledError):
        with contextlib.suppress(ProcessLookupError):
            proc.kill()


@dataclass
class Watch:
    """How a running trial is watched. Every `every` seconds its logs are looked at; once they have been still for `quiet`
    seconds, `judge` is called with their last lines and how long they have been still. It answers "wait" (it is working:
    look again later), "retry" (it is hung: stop it and run it again) or "drop" (stop it, and drop the task)."""
    every: float
    quiet: float
    judge: Callable[[str, float], Awaitable[str]]
    say: Callable[[str, float], None] | None = None     # what the trial is doing, in a line, and how long it has run
    say_every: float = 300.0
    spend: Callable[[float], None] | None = None        # an agent trial's cost so far, each time its logs are looked at


def _container_of(job: Path) -> str:
    """The running container of a job's trial: Harbor names each trial's Docker Compose project after the trial."""
    import subprocess
    try:
        from harbor.environments.docker.docker import _sanitize_docker_compose_project_name as project
    except ImportError:
        project = str.lower
    trials = [project(d.name) for d in job.iterdir() if d.is_dir()] if job.is_dir() else []
    if not trials:
        return ""
    try:
        listed = subprocess.run(["docker", "ps", "--format", '{{.ID}} {{.Label "com.docker.compose.project"}} {{.Label "com.docker.compose.service"}}'],
                                capture_output=True, text=True, timeout=20).stdout.split("\n")
    except (OSError, subprocess.TimeoutExpired):
        return ""
    found = [p for p in (line.split() for line in listed) if len(p) >= 2 and p[1].startswith(tuple(trials))]
    return next((p[0] for p in found if p[2:] == ["main"]), found[0][0] if found else "")


def inside(job: Path, lines: int = 60) -> tuple[int, str]:
    """What the solution or the agent has written so far inside the trial's container, which reaches this machine only
    when the trial ends: its size in bytes, and its last lines. (0, "") when there is no container to read."""
    import subprocess
    cid = _container_of(job)
    if not cid:
        return 0, ""
    script = ('for f in /logs/agent/*.txt /logs/agent/*.log; do [ -f "$f" ] || continue; '
              f'echo "=== $f $(wc -c < "$f")"; tail -n {lines} "$f"; done')
    try:
        out = subprocess.run(["docker", "exec", cid, "sh", "-c", script], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return 0, ""
    size = sum(int(line.split()[-1]) for line in out.splitlines() if line.startswith("=== ") and line.split()[-1].isdigit())
    return size, out


ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
USAGE = {   # agent -> a script that prints its token counts so far, from what it is writing in its container
    "claude-code": "grep -ohE '\"id\":\"msg_[A-Za-z0-9]+\"|\"type\":\"result\"|\"(input_tokens|cache_creation_input_tokens|"
                   "cache_read_input_tokens|output_tokens)\":[0-9]+' /logs/agent/claude-code.txt 2>/dev/null",
    "codex": "grep -rhoE '\"total_token_usage\":\\{[^}]*\\}' /logs/agent/sessions 2>/dev/null | tail -n 1",
}


def tokens_so_far(agent: str, out: str) -> tuple[int, int, int, int]:
    """(fresh input, cached input, cache writes, output) from what USAGE printed. Claude Code repeats a message's usage
    on each of its parts, so each message counts once; Codex keeps a running total, so its last one is all of it."""
    if agent == "codex":
        n = dict((k, int(v)) for k, v in re.findall(r'"(\w+)":(\d+)', out))
        cached = n.get("cached_input_tokens", 0)
        return n.get("input_tokens", 0) - cached, cached, n.get("cache_write_input_tokens", 0), n.get("output_tokens", 0)
    by_message: dict[str, dict[str, int]] = {}
    current = ""
    for token in out.split():
        if token == '"type":"result"':          # the final summary repeats the totals: the messages are already counted
            break
        if token.startswith('"id":'):
            current = token.split('"')[3]
            continue
        key, _, value = token.strip('"').partition('":')
        if current and value.isdigit():
            slot = by_message.setdefault(current, {})
            slot[key] = max(slot.get(key, 0), int(value))
    total = lambda k: sum(m.get(k, 0) for m in by_message.values())      # noqa: E731
    return (total("input_tokens"), total("cache_read_input_tokens"), total("cache_creation_input_tokens"),
            total("output_tokens"))


def spent_so_far(job: Path, agent: str, model: str) -> float | None:
    """What an agent trial that is still running has cost so far, at list price; None when it cannot be read."""
    import subprocess
    script = USAGE.get(agent)
    cid = _container_of(job) if script else ""
    if not cid:
        return None
    try:
        out = subprocess.run(["docker", "exec", cid, "sh", "-c", script], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    return prices.estimate(model, *tokens_so_far(agent, out))


def _name(path: str) -> str:
    return path.rstrip("/").split("/")[-1] or path


def plain_command(command: str) -> str:
    """A shell command an agent ran, said in a few words: what it does, not its text."""
    cmd = " ".join(str(command).split())
    if cmd.startswith(("bash -lc ", "/bin/bash -lc ", "sh -c ")):          # Codex wraps each command in a shell
        cmd = cmd.split(" ", 2)[-1].strip("'\"")
    parts = [x.strip() for x in re.split(r"&&|;|\|\|", cmd) if x.strip()]
    parts = [x for x in parts if x.split()[0] not in ("cd", "export", "source", "set", "ulimit", "true")] or parts
    if parts and not re.search(r"<<", cmd):             # a heredoc's text is no command: read the whole thing
        cmd = parts[0] if len(parts) == 1 else next((x for x in parts if x.split()[0] not in ("echo", "sleep")), parts[-1])
    if cmd.split()[:1] == ["sleep"] or re.match(r"^(timeout \d+ )?(sleep|wait)\b", cmd):
        return "waiting"
    if m := re.search(r"(?:cat|tee)\s*>{1,2}\s*([^\s<;&|]+)|^>\s*([^\s<;&|]+)", cmd):
        return f"writing {_name(m.group(1) or m.group(2))}"
    if re.search(r"<<-?\s*['\"]?\w+", cmd) and re.search(r"\bpython3?\b", cmd):
        return "running a Python snippet"
    if m := re.search(r"\b(?:python3?|Rscript|julia|node|bash|sh)\s+(?:-u\s+)?([^\s;&|-][^\s;&|]*\.(?:py|R|jl|js|sh))", cmd):
        return f"running {_name(m.group(1))}"
    if re.search(r"\bpython3?\s+-c\b", cmd):
        return "running a Python snippet"
    if re.search(r"\b(pip3?|uv|conda|apt-get|apt|npm)\s+(install|add|sync)\b", cmd):
        return "installing packages"
    if re.search(r"\b(pytest|make|cargo|go test|lake build)\b", cmd):
        return "running tests or a build"
    cmd = re.sub(r"^(?:(?:cd|export|source)\s+[^;&]*(?:;|&&)\s*)+", "", cmd)
    first = cmd.split()[0] if cmd else ""
    if first in ("ls", "cat", "head", "tail", "find", "grep", "rg", "wc", "file", "tree", "sed", "awk", "du", "stat"):
        return "looking at files"
    return f"running {first}" if first else "running a command"


def _step(name: str, given: dict) -> str:
    """One tool call of Claude Code, in a few words."""
    path = given.get("file_path") or given.get("path") or given.get("notebook_path") or ""
    if name == "Bash":
        return plain_command(given.get("command", ""))
    if name in ("Write", "NotebookEdit"):
        return f"writing {_name(path)}"
    if name in ("Edit", "MultiEdit"):
        return f"editing {_name(path)}"
    if name == "Read":
        return f"reading {_name(path)}"
    if name in ("Grep", "Glob", "LS"):
        return "looking at files"
    if name in ("TodoWrite", "Task", "Agent"):
        return "planning"
    if name in ("WebSearch", "WebFetch"):
        return "reading the web"
    return f"using {name}"


def _said(text: str) -> str:
    first = re.split(r"(?<=[.!?])\s", " ".join(text.split()), maxsplit=1)[0]
    return f"says: {first[:120]}"


def now_doing(text: str) -> str:
    """The trial's latest step, in a few plain words: from an agent's event stream (Claude Code's or Codex's), what its
    last tool call does ("writing overdisp.py", "running fit.py") or the first sentence it last said; from a solution's
    output, its last line, a progress bar as it stands now."""
    rows = [r for r in text.splitlines() if r.strip() and not r.startswith("=== ")]
    for row in reversed(rows[-400:]):
        if not row.lstrip().startswith("{"):
            continue
        try:
            event = json.loads(row)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        item = event.get("item") if isinstance(event.get("item"), dict) else None
        if item is not None and event.get("type", "").startswith("item."):         # Codex
            kind = item.get("type", "")
            if kind == "command_execution":
                return plain_command(item.get("command", ""))
            if kind == "file_change":
                changed = [_name(c.get("path", "")) for c in item.get("changes") or [] if isinstance(c, dict)]
                return f"editing {', '.join(changed[:3])}" if changed else "editing files"
            if kind == "agent_message" and item.get("text", "").strip():
                return _said(item["text"])
            if kind == "reasoning":
                return "thinking"
            continue
        for part in reversed((event.get("message") or {}).get("content") or [] if event.get("type") == "assistant" else []):
            if part.get("type") == "tool_use":
                return _step(part.get("name", ""), part.get("input") or {})
            if part.get("type") == "text" and part.get("text", "").strip():
                return _said(part["text"])
    plain = [r for r in rows if not r.lstrip().startswith("{")]
    if not plain:
        return "thinking" if rows else ""
    last = ANSI.sub("", plain[-1]).split("\r")
    return " ".join(next((p for p in reversed(last) if p.strip()), "").split())[:160]


def _newest(job: Path) -> float:
    """When anything in the job's folder was last written: Harbor's own log, the agent's log, the verifier's output."""
    try:
        return max((p.stat().st_mtime for p in job.rglob("*") if p.is_file()), default=0.0)
    except OSError:
        return 0.0


def log_tail(job: Path, printed: bytes, lines: int = 60) -> str:
    """The last lines of what a trial wrote, newest file first, for someone to judge whether it is hung."""
    files = sorted((p for p in job.rglob("*") if p.is_file() and p.suffix in (".log", ".txt", ".jsonl", ".out", "")),
                   key=lambda p: p.stat().st_mtime, reverse=True)[:3]
    parts = []
    for p in files:
        try:
            text = p.read_text(errors="replace").splitlines()[-lines:]
        except OSError:
            continue
        parts.append(f"== {p.relative_to(job)} ==\n" + "\n".join(text))
    said = printed.decode(errors="replace").splitlines()[-20:]
    if said:
        parts.append("== harbor run output ==\n" + "\n".join(said))
    return "\n\n".join(parts)[-8000:] or "(nothing was written)"


def remove_containers(job: Path) -> None:
    """Remove every container a job started. Harbor names each trial's Docker Compose project after the trial, so a
    hung Harbor that was killed leaves nothing running behind it."""
    import subprocess
    try:
        from harbor.environments.docker.docker import _sanitize_docker_compose_project_name as project
    except ImportError:
        project = str.lower
    trials = [project(d.name) for d in job.iterdir() if d.is_dir()] if job.is_dir() else []
    if not trials:
        return
    try:
        listed = subprocess.run(["docker", "ps", "-a", "--format", '{{.ID}} {{.Label "com.docker.compose.project"}}'],
                                capture_output=True, text=True, timeout=30).stdout.split("\n")
        ids = [line.split()[0] for line in listed if len(line.split()) == 2 and line.split()[1].startswith(tuple(trials))]
        if ids:
            subprocess.run(["docker", "rm", "-f", *ids], capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        pass


def remove_leftovers(hm_dir: Path) -> int:
    """Remove the containers that earlier runs in this index left behind: one that was quit or died while a trial
    was being stopped, or a Harbor that failed before it took its containers down. Only one run goes in an index at
    a time, so a container whose Compose files lie under its .hm/ belongs to none that is going. Returns how many."""
    import subprocess
    try:
        listed = subprocess.run(["docker", "ps", "-a", "--format",
                                 '{{.ID}} {{.Label "com.docker.compose.project.working_dir"}}'],
                                capture_output=True, text=True, timeout=30).stdout.split("\n")
        ids = [p[0] for p in (line.split(None, 1) for line in listed)
               if len(p) == 2 and p[1].startswith(f"{hm_dir.resolve()}/")]
        if ids:
            subprocess.run(["docker", "rm", "-f", *ids], capture_output=True, timeout=120)
        return len(ids)
    except (OSError, subprocess.TimeoutExpired):
        return 0


on_build: Callable[[str, str], None] | None = None     # (benchmark/task, what is happening): set by a run, for its log
_building: dict[str, asyncio.Lock] = {}      # one build at a time for each image, however many cells ask
_built: dict[str, str] = {}                   # Dockerfile digest -> the image built from it ("" when the build failed)


def _benchmark_of(task_dir: Path) -> str:
    """The benchmark a task belongs to, from its task.toml name ("benchmark/task"). "" when it names none."""
    try:
        name = str((tomllib.loads((task_dir / "task.toml").read_text()).get("task") or {}).get("name", ""))
    except (OSError, tomllib.TOMLDecodeError):
        return ""
    return name.split("/", 1)[0] if "/" in name else ""


def context_key(task_dir: Path) -> str:
    """The short digest of everything in a task's build folder (environment/): its own files are part of its image."""
    h = hashlib.sha256()
    env = task_dir / "environment"
    for f in sorted(p for p in env.rglob("*") if p.is_file()) if env.is_dir() else []:
        h.update(str(f.relative_to(env)).encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()[:12]


def dockerfile_key(task_dir: Path) -> str:
    """The short digest that names the image built from a task's Dockerfile. "" when it has none."""
    dockerfile = task_dir / "environment" / "Dockerfile"
    return hashlib.sha256(dockerfile.read_bytes()).hexdigest()[:12] if dockerfile.is_file() else ""


def prune_images(benchmark: str, keep: set[str]) -> list[str]:
    """Delete the images built once for `benchmark` (labelled by prebuild) whose Dockerfile none of its current tasks
    use, then Docker's dangling build cache: each new version of an adapter can build a new image of tens of GB, and
    the old ones are never used again. An image a container still uses, or another benchmark's, is left. Returns the
    images deleted."""
    import subprocess
    if not benchmark:
        return []
    try:
        listed = subprocess.run(["docker", "images", "--filter", f"label=hm.benchmark={benchmark}", "--format",
                                 "{{.Repository}}:{{.Tag}}"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return []
    gone = []
    for tag in listed.stdout.split():
        name, _, label = tag.removeprefix("hm-env-").partition(":")
        key = name.split("-")[0]                    # named after its Dockerfile's digest first
        stale = "-" not in name and label != "base"   # named by its Dockerfile alone: an earlier hm, which gave every task the first one's files
        if tag.startswith("hm-env-") and (key not in keep or stale):
            if subprocess.run(["docker", "rmi", tag], capture_output=True, timeout=300).returncode == 0:
                gone.append(tag)
                for k in [k for k, v in _built.items() if v == tag]:
                    del _built[k]
    if gone:
        subprocess.run(["docker", "builder", "prune", "-f"], capture_output=True, timeout=600)
    return gone


def prune_for(tasks_dir: Path) -> list[str]:
    """prune_images for the benchmark whose tasks are in `tasks_dir`, keeping the images its tasks use."""
    from ..tasks.intake import find_tasks
    found = find_tasks(tasks_dir) if tasks_dir.is_dir() else []
    if not found:
        return []
    return prune_images(_benchmark_of(found[0]), {k for k in (dockerfile_key(d) for d in found) if k})


def _image_exists(tag: str) -> bool:
    import subprocess
    try:
        return subprocess.run(["docker", "image", "inspect", tag], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


async def prebuild(task_dir: Path) -> tuple[str, str]:
    """Build a task's image once, allowing the task's own build limit, and tag it by its Dockerfile and build folder. Tasks of a benchmark
    often share one heavy image (a model and its weights, say) that takes longer to build than the protocol's limit,
    which is meant for each trial: a trial then starts from this image (run uses it as the task's docker_image) and
    builds nothing. An image already built, by this run or an earlier one, is used as it is. Returns the image's tag
    ("" when there is none to use) and what went wrong (""): a failed build is left to Harbor's own, which reports it."""
    dockerfile = task_dir / "environment" / "Dockerfile"
    if not dockerfile.is_file():
        return "", ""
    dkey, ckey = dockerfile_key(task_dir), context_key(task_dir)
    key = f"{dkey}-{ckey}"          # the image holds the whole build folder: a task's own files make its own image
    if key in _built:
        return _built[key], ""
    async with _building.setdefault(key, asyncio.Lock()):
        if key in _built:
            return _built[key], ""
        tag = f"hm-env-{key}:latest"
        if await asyncio.to_thread(_image_exists, tag):
            _built[key] = tag
            if on_build:            # the log says so: no download, and trials start from it at once
                on_build(f"{_benchmark_of(task_dir)}/{task_dir.name}", f"its image is already built, {tag.split(':')[0]}: reused")
            return tag, ""
        base = f"hm-env-{dkey}:base"    # the first image built from this Dockerfile, with its layers marked as a cache
        cache = ["--cache-from", base] if await asyncio.to_thread(_image_exists, base) else []
        limit = own_limit(task_dir, "environment", "build_timeout_sec", HARBOR_BUILD_DEFAULT)
        name = f"{_benchmark_of(task_dir)}/{task_dir.name}"
        tell = (lambda text: on_build(name, text)) if on_build else (lambda text: None)
        from ..tasks.model import data_gb
        need = min_free_gb + 2 * (data_gb(task_dir) or 0)      # a build holds its data twice: packed and unpacked
        told = False
        while (free := shutil.disk_usage("/").free / 2**30) < need:
            if not told:
                told = True
                tell(f"waiting for disk space to build: {free:.0f} GB free, it needs about {need:.0f} GB "
                     f"(twice its {data_gb(task_dir) or 0:.0f} GB of data, and run.min_free_gb kept free)")
            await asyncio.sleep(30)
        slots = _build_slots()
        if slots.locked():          # another image is building. This task's trials have not started, so no clock runs
            tell("waiting for another image to finish building first: builds share this machine's bandwidth and disk")
        async with slots:
            return await _build(dockerfile, dkey, key, tag, base, cache, limit, tell)


max_builds = 1                       # images built at once: set from hm.toml's run.max_builds when a run starts
min_free_gb = 40.0                   # the free disk a build leaves: set from hm.toml's run.min_free_gb
_slots: tuple[asyncio.AbstractEventLoop, asyncio.Semaphore] | None = None


def _build_slots() -> asyncio.Semaphore:
    """The builds that may run at once (run.max_builds): one semaphore for the run's event loop."""
    global _slots
    loop = asyncio.get_running_loop()
    if _slots is None or _slots[0] is not loop:
        _slots = (loop, asyncio.Semaphore(max(1, max_builds)))
    return _slots[1]


def release_image(task_dir: Path, others: set[str]) -> list[str]:
    """Delete the image built for a task that is finished, its report written or the task dropped: no trial runs from
    it again, and a task's image can hold tens of GB. Its Dockerfile's base image goes too unless `others`, the
    Dockerfile keys of tasks still to run, still need its layers. Returns the tags deleted."""
    import subprocess
    dkey, ckey = dockerfile_key(task_dir), context_key(task_dir)
    if not dkey:
        return []
    tags = [f"hm-env-{dkey}-{ckey}:latest"] + ([] if dkey in others else [f"hm-env-{dkey}:base"])
    gone = []
    for tag in tags:
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            if subprocess.run(["docker", "rmi", tag], capture_output=True, timeout=300, check=False).returncode == 0:
                gone.append(tag)
    _built.pop(f"{dkey}-{ckey}", None)
    return gone


async def _build(dockerfile: Path, dkey: str, key: str, tag: str, base: str, cache: list[str], limit: float,
                 tell) -> tuple[str, str]:
    """Build one image, once its turn has come."""
    task_dir = dockerfile.parent.parent
    said = ""
    tell(f"building its image once, {tag.split(':')[0]}" + (f", from {base.split(':')[0]}'s layers: this takes seconds" if cache else
         ": a large image can take many minutes, and every trial then starts from it"))
    started = time.time()

    async def ticking():
        while True:
            await asyncio.sleep(120)
            tell(f"still building its image, {(time.time() - started) / 60:.0f} min in")
    ticker = asyncio.create_task(ticking())
    try:
        proc = await asyncio.create_subprocess_exec("docker", "build", "-q", "-t", tag, "--build-arg", "BUILDKIT_INLINE_CACHE=1",
                                                    *cache, "--label", f"hm.benchmark={_benchmark_of(task_dir)}",
                                                    "--label", f"hm.dockerfile={dkey}", str(dockerfile.parent),
                                                    stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.DEVNULL,
                                                    stderr=asyncio.subprocess.PIPE)
    except OSError as err:
        ticker.cancel()
        return "", f"docker could not be started: {err}"
    try:
        _, err = await asyncio.wait_for(proc.communicate(), limit)
        if proc.returncode:
            said = (err.decode(errors="replace").strip().splitlines() or ["the build failed"])[-1][:300]
    except asyncio.TimeoutError:
        await _stop(proc)
        said = f"it did not build within the task's own limit of {limit:g} seconds"
    finally:
        ticker.cancel()
    took = time.time() - started
    tell(f"its image did not build: {said}" if said else
         f"its image is built, in {took / 60:.0f} min" if took >= 60 else f"its image is built, in {took:.0f} s")
    if not said and not cache:      # later tasks with this Dockerfile build from its layers, even after Docker's
        import subprocess               # build cache is pruned: only their own files are added
        subprocess.run(["docker", "tag", tag, base], capture_output=True, timeout=60)
    _built[key] = "" if said else tag
    return _built[key], said


GPU_PROBE = r"""
nvidia-smi -L >/dev/null 2>&1 || { echo "nvidia-smi sees no GPU inside the container"; exit 1; }
PY=$(command -v python3 || command -v python || true)
[ -n "$PY" ] || exit 0
"$PY" -c '
import sys
try:
    import torch
except Exception:
    sys.exit(0)
try:
    torch.zeros(1, device="cuda")
except Exception as err:
    print(("PyTorch %s (built for CUDA %s) cannot use the GPU: %s" % (torch.__version__, torch.version.cuda, err)).splitlines()[0][:400])
    sys.exit(1)
'
"""


async def gpu_probe(task_dir: Path) -> str:
    """For a task that asks for a GPU: start its image with the GPU and check that it can be used there, by nvidia-smi
    and, when the image has PyTorch, by PyTorch itself. A library built for a newer CUDA than this machine's driver
    runs fails here, before any trial. Returns what went wrong, or "" (also when the image could not be built: the
    reference check reports that)."""
    if own_limit(task_dir, "environment", "gpus") <= 0:
        return ""
    image, _ = await prebuild(task_dir)
    if not image:
        return ""
    try:
        proc = await asyncio.create_subprocess_exec("docker", "run", "--rm", "--gpus", "all", "--entrypoint", "sh", image, "-c",
                                                    GPU_PROBE, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
                                                    stderr=asyncio.subprocess.STDOUT)
        out, _ = await asyncio.wait_for(proc.communicate(), 300)
    except (OSError, asyncio.TimeoutError) as err:
        return f"the GPU check could not run: {type(err).__name__}"
    if proc.returncode == 0:
        return ""
    said = [line for line in out.decode(errors="replace").splitlines() if line.strip()]
    return (said[-1] if said else "the GPU check failed")[:400]


SHM_MAX_MB = 16384      # the most shared memory a task container is given


def _shm_overlay(task_dir: Path, jobs_dir: Path) -> Path:
    """A Docker Compose overlay that gives the task's container more shared memory (/dev/shm) than Docker's 64 MB:
    half the task's memory, at most SHM_MAX_MB, at least 1 GB. PyTorch's data loaders, among others, pass batches
    through it and die of a bus error when it is too small; benchmarks' own harnesses often start containers with
    --shm-size for this. It changes how the task is run here, not the task."""
    memory = own_limit(task_dir, "environment", "memory_mb", 0.0) or 4096.0
    size = int(max(1024, min(SHM_MAX_MB, memory // 2)))
    path = jobs_dir / f".shm-{size}m.json"
    if not path.is_file():
        path.write_text(json.dumps({"services": {"main": {"shm_size": f"{size}m"}}}))
    return path


def _from_image(task_dir: Path, image: str, scratch: Path) -> Path:
    """A copy of the task that starts from `image` instead of building: its files hard-linked where they can be, and
    its task.toml naming the image. The task itself, and its digest, are left as they are."""
    import tomli_w
    copy = scratch / f"{task_dir.name}"

    def link(src, dst):
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
    shutil.copytree(task_dir, copy, copy_function=link, symlinks=True)
    toml = copy / "task.toml"
    cfg = tomllib.loads(toml.read_text())
    cfg.setdefault("environment", {})["docker_image"] = image
    toml.unlink()                   # a hard link: write a new file, never through to the task's own
    toml.write_text(tomli_w.dumps(cfg))
    return copy


async def run(task_dir: Path, jobs_dir: Path, agent: str, model: str = "", agent_kwargs: dict | None = None,
              with_keys: bool = False, timeout: float = 3 * 3600, max_agent_seconds: float = 0,
              agent_env: dict[str, str] | None = None, max_build_seconds: float = 0,
              max_verifier_seconds: float = 0, watch: Watch | None = None, agent_setup_seconds: float = 0,
              mounts: list[dict] | None = None) -> TrialResult:
    """One Harbor job with one trial. Infrastructure failures come back as a failed result with `error` set.
    `max_build_seconds` and `max_verifier_seconds` cap the task's own limits: a build or a verifier that takes longer
    fails, with Harbor's timeout as the error. With `watch`, a trial whose logs stop moving is judged, and a hung one is
    stopped, its containers removed, and run again or its task dropped, as `watch.judge` says. The task's image is built
    once beforehand (prebuild), so `max_build_seconds` holds each trial's build, not the first build of a shared image."""
    try:
        contract = _task_score_contract(task_dir)
    except ValueError as err:
        return TrialResult(False, 0.0, 0, 0, 0.0, 0.0,
                           contract_error=f"invalid Harbor-Master score contract: {err}")
    image, _ = await prebuild(task_dir)
    scratch = jobs_dir / ".from-image" / uuid.uuid4().hex[:8] if image else None
    target = await asyncio.to_thread(_from_image, task_dir, image, scratch) if scratch else task_dir
    try:
        while True:
            result = await _run_once(target, jobs_dir, agent, model, agent_kwargs, with_keys, timeout, max_agent_seconds,
                                     agent_env, max_build_seconds, max_verifier_seconds, watch, agent_setup_seconds, mounts,
                                     contract)
            if result is not None:
                return result
    finally:
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)


# Where models are served, beyond the endpoints Harbor's own provider table names: the sign-ins a subscription uses
# (no API key to read an endpoint from), and what an agent reports to while it works. Any other is added in hm.toml.
MORE_HOSTS = ("chatgpt.com", "auth.openai.com", "statsig.anthropic.com", "sentry.io", "api.moonshot.ai",
              "api.githubcopilot.com", "aistudio.google.com")
more_agent_hosts: list[str] = []        # hm.toml's run.agent_hosts: a model served somewhere this version does not know


@lru_cache(maxsize=1)
def model_hosts() -> tuple[str, ...]:
    """Every host a model may be served at, as Harbor's own provider table names them (Anthropic, OpenAI, Google,
    DeepSeek, Groq, Kimi, MiniMax, Mistral, xAI, OpenRouter and the rest), with the sign-in hosts a subscription uses.
    A restricted task allows these for the agent alone: Harbor adds an endpoint itself only where it can read one from
    an API key, and a subscription leaves it nothing to read, so the trial never reaches its model."""
    from urllib.parse import urlsplit
    found = set(MORE_HOSTS)
    try:
        from harbor.agents.agent_auth_resolution import PROVIDERS
    except Exception:           # another version of Harbor: the sign-in hosts stand alone
        PROVIDERS = {}
    for access in PROVIDERS.values():
        for url in (getattr(access, "base_urls", None) or {}).values():
            host = urlsplit(str(url)).hostname
            if host and "*" not in host:
                found.add(host)
    for name in ("ANTHROPIC_BASE_URL", "OPENAI_BASE_URL", "OPENAI_API_BASE", "GOOGLE_GEMINI_BASE_URL"):
        host = urlsplit(os.environ.get(name, "")).hostname      # a proxy this machine puts in front of a model
        if host:
            found.add(host)
    return tuple(sorted(found))


def agent_hosts(task_dir: Path, agent: str) -> list[str]:
    """The hosts to allow the agent during a trial: none when the task's own network is public, since Harbor ignores
    an allowlist there. The same for every agent, so an agent this version has never heard of still reaches its
    model."""
    from ..tasks.adapter import network_of
    try:
        cfg = tomllib.loads((task_dir / "task.toml").read_text())
    except (OSError, tomllib.TOMLDecodeError):
        return []
    if network_of(cfg) == "public":
        return []
    return sorted(set(model_hosts()) | set(more_agent_hosts))


HARBOR_AGENT_SETUP = 360.0          # what Harbor allows for installing an agent in the container, unless told otherwise


async def _run_once(task_dir, jobs_dir, agent, model, agent_kwargs, with_keys, timeout, max_agent_seconds, agent_env,
                    max_build_seconds, max_verifier_seconds, watch, agent_setup_seconds=0, mounts=None,
                    contract: ScoreContract | None = None) -> TrialResult | None:
    """One try. None when it hung and is to be run again."""
    name = f"{agent}-{uuid.uuid4().hex[:8]}"
    jobs_dir.mkdir(parents=True, exist_ok=True)
    # --yes: nobody can answer Harbor here (it would wait unseen, as it does for a task that reads host variables)
    cmd = [binary(), "run", "-p", str(task_dir), "-a", agent, "-o", str(jobs_dir), "--job-name", name, "-q", "--yes"]
    if model:
        cmd += ["-m", model]
    for k, v in (agent_kwargs or {}).items():
        if v:
            cmd += ["--ak", f"{k}={v}"]
    for k, v in (agent_env or {}).items():      # settings for the agent, such as an output limit. Never a key
        cmd += ["--ae", f"{k}={v}"]
    for flag, cap, own in (("--environment-build-timeout-multiplier", max_build_seconds,
                            own_limit(task_dir, "environment", "build_timeout_sec", HARBOR_BUILD_DEFAULT)),
                           ("--verifier-timeout-multiplier", max_verifier_seconds, own_limit(task_dir, "verifier"))):
        if cap and own > cap:          # Harbor scales the task's own limit: a factor brings it down to the cap
            cmd += [flag, f"{cap / own:.6f}"]
    from ..tasks.environments import machine
    here = machine()
    for flag, key in (("--override-cpus", "cpus"), ("--override-memory-mb", "memory_mb")):
        # a task may ask for more than this machine has: Docker refuses more CPUs than there are, and more memory
        # than there is limits nothing, so the trial gets what is here
        if here[key] and own_limit(task_dir, "environment", key) > here[key]:
            cmd += [flag, str(here[key])]
    if mounts:                  # the agent's own program, from this machine's cache: Harbor then installs nothing
        cmd += ["--mounts", json.dumps(mounts)]
    for host in agent_hosts(task_dir, agent):       # its model's API, where the task's own network is restricted
        cmd += ["--allow-agent-host", host]
    cmd += ["--extra-docker-compose", str(_shm_overlay(task_dir, jobs_dir))]
    if agent_setup_seconds > HARBOR_AGENT_SETUP:       # installing Node.js and the agent in a bare image takes minutes
        cmd += ["--agent-setup-timeout-multiplier", f"{agent_setup_seconds / HARBOR_AGENT_SETUP:.4f}"]
        timeout += agent_setup_seconds
    if max_agent_seconds:
        own = agent_limit(task_dir)
        if own > max_agent_seconds:        # Harbor scales the task's own limit, so cap it by a factor
            cmd += ["--agent-timeout-multiplier", f"{max_agent_seconds / own:.6f}"]
        timeout = min(own or max_agent_seconds, max_agent_seconds) + 3600 + agent_setup_seconds     # room for setup and the verifier
    env = dict(os.environ)
    if with_keys:      # only an agent trial gets keys, and only through the process environment
        env.update(keys.agent_env(agent))
    proc = await asyncio.create_subprocess_exec(*cmd, env=env, stdin=asyncio.subprocess.DEVNULL,   # a question ends, never waits
                                                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    job = jobs_dir / name
    printed = bytearray()

    async def pump() -> None:
        while chunk := await proc.stdout.read(4096):
            printed.extend(chunk)

    reader = asyncio.create_task(pump())
    loop = asyncio.get_running_loop()
    deadline, moved, seen = loop.time() + timeout, loop.time(), None
    started = said = loop.time()
    try:
        while True:
            left = deadline - loop.time()
            if left <= 0:
                raise asyncio.TimeoutError
            try:
                await asyncio.wait_for(asyncio.shield(proc.wait()), min(left, watch.every, 60) if watch else left)
                break
            except asyncio.TimeoutError:
                if watch is None or loop.time() >= deadline:
                    continue
            now = loop.time()
            size, text = await asyncio.to_thread(inside, job)       # what it has written in its container so far
            if watch.spend and agent in USAGE:
                so_far = await asyncio.to_thread(spent_so_far, job, agent, model)
                if so_far is not None:
                    watch.spend(so_far)
            state = (len(printed), _newest(job), size)
            if watch.say and now - said >= watch.say_every:
                said = now
                doing = now_doing(text)
                watch.say(doing or "running, with nothing printed yet", now - started)
            if state != seen:
                seen, moved = state, now
                continue
            if now - moved < watch.quiet:
                continue
            verdict = await watch.judge((text[-6000:] + "\n\n" if text else "") + log_tail(job, bytes(printed)), now - moved)
            if verdict == "wait":           # it is working, only quietly: look again after another quiet spell
                moved = loop.time()
                continue
            await _stop(proc)
            remove_containers(job)
            if verdict == "drop":
                raise TaskDropped("hung", f"a trial was stuck for {(now - moved) / 60:.0f} minutes, and was dropped")
            return None
        await reader
    except (asyncio.TimeoutError, asyncio.CancelledError):
        await _stop(proc)
        remove_containers(job)
        raise
    finally:
        reader.cancel()
    await asyncio.to_thread(remove_containers, job)     # Harbor that failed may not have taken its own down
    out = bytes(printed)
    results = [p for p in job.glob("*/result.json")]
    if not results:
        tail = out.decode(errors="replace")[-400:]
        return TrialResult(False, 0.0, 0, 0, 0.0, 0.0, error=f"Harbor produced no trial result. {tail}", artifact=str(job),
                           job=str(job))
    r = json.loads(results[0].read_text())
    said = results[0].parent / "agent" / "exit-code.txt"
    try:
        exit_code = int(said.read_text().strip()) if said.is_file() else None
    except ValueError:
        exit_code = None
    channels, reward_key, reward, threshold, passed, contract_error = scored_rewards(r.get("verifier_result") or {}, contract)
    usage = r.get("agent_result") or {}
    err = r.get("exception_info")
    tokens_in, cached = int(usage.get("n_input_tokens") or 0), int(usage.get("n_cache_tokens") or 0)
    cost = float(usage.get("cost_usd") or 0.0)
    if not cost:        # an agent on a subscription, or an API that names no price: its tokens at list price
        cost = prices.estimate(model, tokens_in - min(cached, tokens_in), min(cached, tokens_in), 0,
                               int(usage.get("n_output_tokens") or 0)) or 0.0
    return TrialResult(
        passed=passed, reward=reward,
        tokens_in=tokens_in, tokens_out=int(usage.get("n_output_tokens") or 0),
        cost=cost, seconds=_seconds(r.get("agent_execution")),
        agent_version=str((r.get("agent_info") or {}).get("version") or ""),
        verifier_seconds=_seconds(r.get("verifier")), checksum=str(r.get("task_checksum") or ""),
        artifact=str(results[0].parent), error="" if graded(err) else explain(err),
        ended=explain(err) if graded(err) else "", job=str(job), exit_code=exit_code,
        reward_channels=channels, reward_key=reward_key, pass_threshold=threshold, contract_error=contract_error)


def with_solution(task_dir: Path, files: dict[str, str], scratch: Path) -> Path:
    """A copy of the task whose solution/ has the given files written over it, for a mutant run."""
    copy = scratch / f"{task_dir.name}-{uuid.uuid4().hex[:6]}" / task_dir.name
    shutil.copytree(task_dir, copy, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    for rel, content in files.items():
        target = (copy / "solution" / rel).resolve()
        if copy.resolve() not in target.parents:
            raise ValueError(f"mutant file {rel} is outside the task")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return copy


MAX_KEPT_FILE = 5 * 1024 * 1024       # for the task's own output files under artifacts/, which can be huge.
                                      # The trajectory and the verifier's output are always kept whole


def settle(result: TrialResult, keep: bool, trials_dir: Path, label: str, relative_to: Path) -> TrialResult:
    """Keep a run's files only when they are evidence, as one archive that unpacks to a whole Harbor trial folder:
    agent/, verifier/, artifacts/, config.json, lock.json and the result. Remove Harbor's working folder either way.

    An agent trial is evidence, and so is any run that went wrong. A reference solution that passed or a
    no-op that failed is not: the ledger record says all there is to say.
    """
    source, job = Path(result.artifact) if result.artifact else None, Path(result.job) if result.job else None
    result.artifact = ""
    if keep and source is not None and source.exists():
        trials_dir.mkdir(parents=True, exist_ok=True)
        archive = trials_dir / f"{label}.tar.gz"
        omitted = []
        with tarfile.open(archive, "w:gz") as tar:
            for f in sorted(p for p in source.rglob("*") if p.is_file()):
                rel = f.relative_to(source)
                if rel.parts[0] == "artifacts" and f.stat().st_size > MAX_KEPT_FILE:      # never the trajectory
                    omitted.append(f"{rel}  {f.stat().st_size} bytes")
                    continue
                tar.add(f, arcname=str(rel))
            if omitted:
                note = ("Left out for size:\n" + "\n".join(omitted) + "\n").encode()
                info = tarfile.TarInfo("OMITTED.txt")
                info.size = len(note)
                tar.addfile(info, io.BytesIO(note))
        result.artifact = str(archive.relative_to(relative_to))
    if job is not None:
        shutil.rmtree(job, ignore_errors=True)
    result.job = ""
    return result
