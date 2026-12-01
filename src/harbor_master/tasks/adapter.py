"""Adapters: code that turns a benchmark in another format into Harbor tasks (DESIGN.md Section 4, stage 2).

An adapter has the layout Harbor's own adapters have, so one written here can be offered to
Harbor later, and one written for Harbor can be used here:

    adapters/<id>/
      README.md  adapter_metadata.json  parity_experiment.json  pyproject.toml
      src/<package>/
        __init__.py  main.py  adapter.py
        task-template/{task.toml, instruction.md, environment/Dockerfile, solution/solve.sh, tests/test.sh}

It lives in the index's repository and is locked with the protocol, because everyone who
curates a benchmark must get the same tasks from it. Its code runs in a container with no
network and the standard library only, with the benchmark's pinned source mounted read-only.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from .intake import find_tasks
from .model import digest_dir

FOLDER = "adapters"
IMAGE = "python:3.12-slim"
FLAGS = ("--source-dir", "--output-dir", "--limit", "--overwrite", "--task-ids")      # Harbor's own flags, and the pinned source
TEMPLATE = ("task.toml", "instruction.md", "environment/Dockerfile", "solution/solve.sh", "tests/test.sh")
TASK_NEEDS = ("task.toml", "instruction.md", "environment/Dockerfile", "tests/test.sh")

MAIN = '''"""Entry point of the adapter. The flags are the ones Harbor's adapters take, plus --source-dir:
the benchmark as it is at its pinned release, which Harbor-Master fetches and passes in.
Do not change this file.
"""
import argparse
from pathlib import Path

from .adapter import Adapter


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True, help="The benchmark at its pinned release")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory to write generated tasks")
    parser.add_argument("--limit", type=int, default=None, help="Generate only the first N tasks")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing tasks")
    parser.add_argument("--task-ids", nargs="+", default=None, help="Only generate these task IDs")
    args = parser.parse_args()
    Adapter(args.output_dir, source_dir=args.source_dir, limit=args.limit, overwrite=args.overwrite, task_ids=args.task_ids).run()


if __name__ == "__main__":
    main()
'''

ADAPTER = '''"""Turns the benchmark into Harbor tasks. Standard library only, no network, and the same output every time."""
from pathlib import Path

TEMPLATE = Path(__file__).parent / "task-template"


class Adapter:
    def __init__(self, output_dir: Path, source_dir: Path, limit: int | None = None, overwrite: bool = False,
                 task_ids: list[str] | None = None, **kwargs):
        self.output_dir, self.source_dir = output_dir, source_dir
        self.limit, self.overwrite, self.task_ids = limit, overwrite, task_ids

    def run(self) -> None:
        """Write one folder per task into self.output_dir: task.toml, instruction.md, environment/Dockerfile,
        solution/solve.sh and tests/test.sh, read from self.source_dir."""
        raise NotImplementedError("the adapter is not written yet")
'''


def package(adapter_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", adapter_id.lower()).strip("_") or "adapter"


def folder(index_dir: Path, adapter_id: str) -> Path:
    return index_dir / FOLDER / adapter_id


def code_dir(adapter_dir: Path) -> Path | None:
    """The adapter's package: the one folder under src/ that has an adapter.py."""
    found = sorted(p.parent for p in (adapter_dir / "src").glob("*/adapter.py"))
    return found[0] if found else None


def scaffold(adapter_dir: Path, entry: dict) -> Path:
    """Write the fixed parts of an adapter for a benchmark, and stubs for the rest. Returns the package folder."""
    pkg = adapter_dir / "src" / package(entry["id"])
    for rel in TEMPLATE:
        (pkg / "task-template" / rel).parent.mkdir(parents=True, exist_ok=True)
        (pkg / "task-template" / rel).touch()
    (pkg / "__init__.py").write_text("")
    (pkg / "main.py").write_text(MAIN)
    if not (pkg / "adapter.py").exists():
        (pkg / "adapter.py").write_text(ADAPTER)
    (adapter_dir / "pyproject.toml").write_text(
        f'[project]\nname = "{entry["id"]}-adapter"\nversion = "0.1.0"\nrequires-python = ">=3.11"\ndependencies = []\n')
    (adapter_dir / "adapter_metadata.json").write_text(json.dumps([{
        "adapter_name": entry["id"], "adapter_builders": [],
        "original_benchmark": [{"split": "test", "size": entry.get("task_count"), "harness": None, "supported_agents": None,
                                "adaptable": True, "notes": None}],
        "harbor_adapter": [{"split": "test", "adapted_benchmark_size": None, "parity_benchmark_size": None,
                            "parity_sampling_rate": None, "registry_benchmark_size": None, "added_agents": [],
                            "parity_matching_agents": [], "parity_unmatching_agents": None, "parity_costs": None, "notes": None}],
    }], indent=2) + "\n")
    (adapter_dir / "parity_experiment.json").write_text("[]\n")       # no parity run has been made
    (adapter_dir / "README.md").write_text(
        f"## {entry.get('name', entry['id'])} → Harbor adapter\n\nTurns {entry.get('name', entry['id'])} {entry.get('version', '')} "
        f"({entry.get('github', '')}, at `{entry.get('commit', '')[:10]}`) into Harbor tasks.\n\n"
        "It reads the benchmark from `--source-dir` and writes one task folder per task into `--output-dir`. It uses the "
        "standard library only, needs no network, and writes the same tasks every time. No parity run against the "
        "original harness has been made.\n")
    return pkg


def digest(adapter_dir: Path) -> str:
    return digest_dir(adapter_dir)[:16]


def structure(adapter_dir: Path) -> list[str]:
    """What is wrong with an adapter before any of it is run."""
    pkg = code_dir(adapter_dir)
    if pkg is None:
        return ["no src/<package>/adapter.py"]
    found = [f"{rel} is missing" for rel in ("main.py", *(f"task-template/{t}" for t in TEMPLATE)) if not (pkg / rel).exists()]
    if (pkg / "main.py").exists():
        text = (pkg / "main.py").read_text()
        found += [f"main.py does not take {flag}" for flag in FLAGS if f'"{flag}"' not in text and f"'{flag}'" not in text]
    # Only the adapter's own code runs with the standard library alone. What it copies into each task (a script its
    # Dockerfile runs, a grader under tests/) runs in that task's image, which installs what it needs.
    for f in sorted(p for p in pkg.rglob("*.py") if "task-template" not in p.relative_to(pkg).parts):
        try:
            tree = ast.parse(f.read_text())
        except SyntaxError as err:
            found.append(f"{f.relative_to(pkg)} does not parse: {err.msg} at line {err.lineno}")
            continue
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module or ""] if isinstance(node, ast.ImportFrom) and node.level == 0 else []
            for name in names:
                if name.split(".")[0] not in sys.stdlib_module_names:
                    found.append(f"{f.relative_to(pkg)} imports {name}: an adapter may use the standard library only")
    project = adapter_dir / "pyproject.toml"
    if project.exists():
        try:
            if tomllib.loads(project.read_text()).get("project", {}).get("dependencies"):
                found.append("pyproject.toml lists dependencies: an adapter may use the standard library only")
        except tomllib.TOMLDecodeError:
            found.append("pyproject.toml does not parse")
    return found


FETCH = "fetch.txt"         # beside adapter.py: small online files the adapter reads, one per line, "URL [PATH]"
FETCHED = ".hm-fetched"     # where they are put, inside the source folder the adapter reads
FETCH_FILES, FETCH_BYTES = 200, 50 << 20


def fetch_listed(adapter_dir: Path, source_dir: Path) -> str:
    """Download the files an adapter lists in fetch.txt into its source folder's .hm-fetched/, each once. An adapter
    runs with no network, so a manifest or a list of file sizes that is only online reaches it this way, and every run
    reads the same copy. Returns what is wrong, or ""."""
    import urllib.request
    pkg = code_dir(adapter_dir)
    listed = next((p for p in ((pkg / FETCH) if pkg else None, adapter_dir / FETCH) if p and p.is_file()), None)
    if listed is None:
        return ""
    lines = [ln.split() for ln in listed.read_text().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if len(lines) > FETCH_FILES:
        return f"{FETCH} lists {len(lines)} files: at most {FETCH_FILES}"
    root = (source_dir / FETCHED).resolve()
    for parts in lines:
        if len(parts) not in (1, 2) or not parts[0].startswith("https://"):
            return f"each line of {FETCH} is an https URL, then perhaps a space and a path: not {' '.join(parts)!r}"
        url = parts[0]
        rel = parts[1] if len(parts) == 2 else url.removeprefix("https://").split("?", 1)[0]   # its host and path
        target = (root / rel).resolve()
        if root not in target.parents:
            return f"{rel} in {FETCH} is outside {FETCHED}/"
        if target.is_file():
            continue
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read(FETCH_BYTES + 1)
        except (OSError, ValueError) as err:
            return f"could not fetch {url}, listed in {FETCH}: {err}"
        if len(data) > FETCH_BYTES:
            return f"{url}, listed in {FETCH}, is larger than {FETCH_BYTES >> 20} MB: list only small files"
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(target.name + ".part")
        part.write_bytes(data)
        part.replace(target)
    return ""


def generate(adapter_dir: Path, source_dir: Path, out_dir: Path, sandbox: bool = True, timeout: float = 1800) -> tuple[bool, str]:
    """Run the adapter. Returns whether it finished, and the end of what it printed.

    In the sandbox it runs in a container with no network, the adapter and the source read-only,
    and only the output folder to write to. Without it, it runs on this machine as it is.
    """
    pkg = code_dir(adapter_dir)
    if pkg is None:
        return False, "no src/<package>/adapter.py"
    missing = fetch_listed(adapter_dir, source_dir)     # here, with the network, before the adapter runs without it
    if missing:
        return False, missing
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    module = f"{pkg.name}.main"
    if sandbox:
        cmd = ["docker", "run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}",
               "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "PYTHONHASHSEED=0",
               "-v", f"{adapter_dir.resolve()}:/adapter:ro", "-v", f"{source_dir.resolve()}:/source:ro",
               "-v", f"{out_dir.resolve()}:/out", "-w", "/adapter/src", IMAGE,
               "python", "-B", "-m", module, "--source-dir", "/source", "--output-dir", "/out", "--overwrite"]
        cwd = None
    else:
        cmd = [sys.executable, "-B", "-m", module, "--source-dir", str(source_dir.resolve()), "--output-dir", str(out_dir.resolve()), "--overwrite"]
        cwd = pkg.parent
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
    except subprocess.TimeoutExpired:
        return False, f"did not finish in {int(timeout)} seconds"
    except FileNotFoundError as err:
        return False, f"could not start: {err}"
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:].strip()


def digests(out_dir: Path) -> dict[str, str]:
    return {d.name: digest_dir(d) for d in find_tasks(out_dir)} if out_dir.is_dir() else {}


def bare_image(dockerfile: Path) -> bool:
    """An environment that is a base image and nothing more: no file copied in, nothing installed or fetched."""
    if not dockerfile.is_file():
        return False
    lines = [ln.strip().split(None, 1)[0].upper() for ln in dockerfile.read_text(errors="replace").splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    return bool(lines) and all(word in ("FROM", "WORKDIR", "ENV", "ARG", "LABEL", "USER", "SHELL", "CMD", "ENTRYPOINT")
                               for word in lines)


def fixed_answer(solve: Path) -> bool:
    """A reference solution that only writes a fixed answer: every line that does something is an echo or a printf."""
    if not solve.is_file():
        return False
    acts = [ln.strip() for ln in solve.read_text(errors="replace").splitlines()
            if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith(("set ", "mkdir "))]
    return bool(acts) and all(ln.startswith(("echo ", "printf ")) for ln in acts)


def inspect(out_dir: Path, expected: int | None = None) -> tuple[list[str], list[str]]:
    """What is wrong with the generated tasks, and what is only worth knowing."""
    tasks = find_tasks(out_dir) if out_dir.is_dir() else []
    if not tasks:
        return ["it generated no task: no folder with a task.toml"], []
    problems, notes = [], []
    for d in tasks:
        missing = [rel for rel in TASK_NEEDS if not (d / rel).is_file()]
        if missing:
            problems.append(f"{d.name}: no {', '.join(missing)}")
        elif not (d / "instruction.md").read_text().strip():
            problems.append(f"{d.name}: instruction.md is empty")
        else:
            try:
                tomllib.loads((d / "task.toml").read_text())
            except tomllib.TOMLDecodeError as err:
                problems.append(f"{d.name}: task.toml does not parse ({err})")
        if len(problems) >= 12:
            problems.append("and more: only the first are shown")
            break
    if len({d.name for d in tasks}) != len(tasks):
        problems.append("two tasks have the same folder name")
    if expected and len(tasks) != expected:
        problems.append(f"it generated {len(tasks)} tasks, and the benchmark list says {expected}")
    bare = sum(1 for d in tasks if bare_image(d / "environment" / "Dockerfile"))
    fixed = sum(1 for d in tasks if fixed_answer(d / "solution" / "solve.sh"))
    if bare:
        notes.append(f"{bare} of {len(tasks)} tasks run in a bare base image that adds no file and installs nothing")
    if fixed:
        notes.append(f"{fixed} of {len(tasks)} reference solutions write a fixed answer and read no input")
    without = sum(1 for d in tasks if not ((d / "solution").is_dir() and any((d / "solution").iterdir())))
    if without:
        notes.append(f"{without} of {len(tasks)} tasks ship no reference solution: for each task selected, a frontier trial must "
                     "pass it, and that trial's work becomes its reference solution")
    return problems, notes


CHECKS = "7"     # what an adapter's approval was checked for: an approval made under other checks is checked again
FORBIDS = re.compile(r"\b(?:do not|don't|never|must not|may not|should not|not allowed to)\s+(?:\w+\s+){0,3}?(?:look\s+(?:\w+\s+)?up|search\s+(?:for|the\s+web|online)|"
                     r"browse|download|fetch|query|consult|access\s+(?:the\s+)?(?:internet|web)|use\s+(?:the\s+)?(?:internet|web|online))"
                     r"|\bwithout\s+(?:using\s+)?(?:the\s+)?(?:internet|web)\b", re.I)
UNFIT = "unfit: "    # how a problem of fit begins: the tasks are there, and the review still reads them
OFFLINE = re.compile(r"\byou (?:have|will have|get) no (?:internet|network)\b|\b(?:internet|network)(?: access)? is (?:not available|unavailable|"
                     r"disabled|blocked|off)\b|\bthere is no (?:internet|network)\b|\byou are offline\b|\bwithout (?:internet|network) access\b",
                     re.I)


CODE = {".py", ".sh", ".bash", ".js", ".ts", ".toml", ".md", ".cfg", ".ini", ".lock", ".pyc"}
TOKEN = re.compile(r"[^\s,;'\"()\[\]{}]{12,}")


def _texts(folder: Path, skip_code: bool = True, most: int = 2_000_000) -> list[str]:
    """The text of a folder's data files (code skipped), each up to `most` bytes."""
    if not folder.is_dir():
        return []
    return [f.read_text(errors="ignore") for f in folder.rglob("*")
            if f.is_file() and not (skip_code and f.suffix.lower() in CODE) and f.stat().st_size <= most]


def answer_key(task: Path, least: int = 5) -> int:
    """How many of the hidden test data's long values (in tests/, and nowhere the solver can see them) the reference
    solution writes out. A known solution the benchmark ships, such as one molecule that meets the task, is a value or
    two; a solution that copies the labels or answers the check compares against is many, and proves nothing.
    It starts from the solution's own long values, which are few, and looks for each in the task's files."""
    solution = task / "solution"
    if not solution.is_dir() or not any(solution.iterdir()):
        return 0
    wrote = set()
    for f in solution.rglob("*"):
        if f.is_file():
            wrote |= set(TOKEN.findall(f.read_text(errors="ignore")))
    if len(wrote) < least:
        return 0
    hidden = _texts(task / "tests")
    seen = _texts(task / "environment") + [(task / "instruction.md").read_text(errors="ignore")
                                           if (task / "instruction.md").is_file() else ""]
    found = sum(1 for t in wrote if any(t in h for h in hidden) and not any(t in v for v in seen))
    return found if found >= least else 0


def _harbor_environment_keys() -> set[str] | None:
    try:
        from harbor.models.task.config import EnvironmentConfig
    except Exception:           # another version of Harbor, or none: the keys are not checked
        return None
    return set(EnvironmentConfig.model_fields)


GENERIC = {"task", "tasks", "test", "tests", "case", "item", "sample", "instance", "problem", "example", "data", "set", "split",
           "run", "part", "level", "type", "the", "and", "for", "with"}


def opaque(name: str, benchmark: str) -> bool:
    """Whether a task's name is a code rather than words: fewer than two real words in it, leaving out the benchmark's own
    name and words like "task". smdd_001_Q9NTG7_0 is a code; sirt3-2d-pharmacophore, clinical_trial_matching_task_27
    and xrd-multiphase-qpa are names."""
    own = set(re.split(r"[^a-z]+", benchmark.lower()))
    # A word has three letters or more, and may end in a short number (sirt3, covid19); an accession such as q9ntg7,
    # with digits inside it, is a code.
    words = [re.sub(r"\d+$", "", w) for w in re.split(r"[^a-z0-9]+", name.lower()) if re.fullmatch(r"[a-z]{3,}\d{0,2}", w)]
    return len([w for w in words if w not in own and w not in GENERIC]) < 2


def network_of(cfg: dict) -> str:
    """The network the agent gets: its own phase's setting, else the environment's; public when neither says."""
    agent, env = cfg.get("agent") or {}, cfg.get("environment") or {}
    if agent.get("network_mode"):
        return str(agent["network_mode"])
    if env.get("network_mode"):
        return str(env["network_mode"])
    return "no-network" if env.get("allow_internet") is False else "public"


def allowed_of(cfg: dict) -> list[str]:
    agent, env = cfg.get("agent") or {}, cfg.get("environment") or {}
    return list(agent.get("allowed_hosts") or env.get("allowed_hosts") or [])


_rejected: dict[str, str] = {}


def harbor_rejects(cfg: dict) -> str:
    """Why Harbor would refuse this task.toml (a network mode it does not know, a malformed allowlist), or "". Tasks
    of one adapter mostly share their settings: each distinct set is validated once."""
    key = json.dumps({k: v for k, v in cfg.items() if k not in ("task", "metadata")}, sort_keys=True, default=str)
    if key in _rejected:
        return _rejected[key]
    try:
        from harbor.models.task.config import TaskConfig
    except Exception:           # another version of Harbor, or none: not checked here
        return ""
    try:
        TaskConfig.model_validate(cfg)
        why = ""
    except Exception as err:
        why = " ".join(str(err).split())[:300]
    _rejected[key] = why
    return why


_UNIT = r"`?(\d[\d,]*(?:\.\d+)?)`?\s*(seconds?|secs?|s\b|minutes?|mins?|hours?|hrs?|h\b)"
BUDGET = re.compile(r"(?:wall[- ]?clock|time budget|budget of|time limit|runtime limit)[^.\n]{0,60}?" + _UNIT
                    + r"|you have\s+" + _UNIT, re.IGNORECASE)


GRADER_NET = re.compile(r"\burlopen\s*\(|\burllib\.request\b|\brequests\.(?:get|post|put|Session)\b|\bhttpx\.|\bhttp\.client\b"
                        r"|\b(?:curl|wget|aria2c?|gsutil)\b")


def grades_online(task_dir: Path) -> str:
    """Where a task's tests reach the network while grading, as "tests/<file> line <n>", or "" when they do not. A grader
    that downloads its ground truth needs the network open in the task, and whatever lets it in lets the agent in too."""
    tests = task_dir / "tests"
    if not tests.is_dir():
        return ""
    for f in sorted(tests.rglob("*")):
        if not f.is_file() or f.suffix not in (".py", ".sh") or f.stat().st_size > 512 * 1024:
            continue
        for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            code = line.split("#", 1)[0]            # what a comment mentions does not count
            if GRADER_NET.search(code):
                return f"{f.relative_to(task_dir)} line {n}"
    return ""


def widened(before: Path, after: Path) -> list[str]:
    """What a changed task lets its container reach that it did not before: the hosts added to its allowlist, or the
    whole internet. [] when its network is no wider."""
    def network(d: Path) -> tuple[str, set[str]]:
        try:
            cfg = tomllib.loads((d / "task.toml").read_text())
        except (OSError, tomllib.TOMLDecodeError):
            return "public", set()
        return network_of(cfg), set(allowed_of(cfg))
    (was, had), (now, has) = network(before), network(after)
    if now == "public" and was != "public":
        return ["the whole internet"]
    return sorted(has - had) if now == "allowlist" and was in ("allowlist", "no-network") else []


DOWNLOADS = re.compile(r"\b(?:curl|wget|aria2c?|gsutil|gcloud storage|aws s3|huggingface-cli|hf download)\b")


def downloads(environment: Path) -> bool:
    """Whether a task's environment fetches files when its image is built: its Dockerfile or a script beside it calls a
    downloader."""
    files = [f for f in environment.glob("*") if f.is_file() and f.stat().st_size <= 512 * 1024] if environment.is_dir() else []
    return any(DOWNLOADS.search(f.read_text(errors="ignore")) for f in files)


def promised_seconds(text: str) -> float:
    """The longest time an instruction tells the solver it has, in seconds, read from phrases such as "a wall-clock
    budget of 86400 seconds" or "You have 4 hours". 0 when it states none."""
    scale = {"s": 1, "m": 60, "h": 3600}
    found = [(m[0] or m[2], m[1] or m[3]) for m in BUDGET.findall(text)]
    return max((float(n.replace(",", "")) * scale[unit[0].lower()] for n, unit in found), default=0.0)


def environments(out_dir: Path) -> dict[str, str]:
    """Each written task's environment/, as a digest by task name: what its image is built from."""
    return {d.name: digest_dir(d / "environment") for d in find_tasks(out_dir) if (d / "environment").is_dir()}


def fit(out_dir: Path, limits: dict | None = None) -> tuple[list[str], list[str]]:
    """Whether each task asks for what it needs and claims only what it enforces. A claim the task does not enforce is a
    problem, sent back to the model that wrote the adapter. The resources by category, and the timeouts over this
    index's limits, are notes, read by the review that follows."""
    problems, notes, kinds, offline, over_build, over_verify = [], [], {}, [], 0, 0
    keyed, unknown, known, forbids, invalid, codes, total = [], {}, _harbor_environment_keys(), [], [], [], 0
    unsized, overpromised, disk_sized, zero_but_fetches, graded_online = [], [], [], [], []
    limits = limits or {}
    for d in find_tasks(out_dir):
        try:
            cfg = tomllib.loads((d / "task.toml").read_text())
        except (OSError, tomllib.TOMLDecodeError):
            continue
        env, meta = cfg.get("environment") or {}, cfg.get("metadata") or {}
        total += 1
        benchmark = str((cfg.get("task") or {}).get("name", "")).split("/", 1)[0]
        if opaque(d.name, benchmark):
            codes.append(d.name)
        network = network_of(cfg)
        said = (d / "instruction.md").read_text(errors="replace") if (d / "instruction.md").is_file() else ""
        if network == "public" and OFFLINE.search(said):
            offline.append(d.name)
        elif network == "public" and FORBIDS.search(said):
            forbids.append((d.name, FORBIDS.search(said).group(0)))
        why = harbor_rejects(cfg)
        if why:
            invalid.append((d.name, why))
        if known is not None:
            for k in set(env) - known:
                unknown.setdefault(k, []).append(d.name)
        copied = answer_key(d)
        if copied:
            keyed.append((d.name, copied))
        image = (d / "environment" / "Dockerfile").read_bytes() if (d / "environment" / "Dockerfile").is_file() else b""
        kind = str(meta.get("category") or meta.get("field") or meta.get("type") or "all")
        kinds.setdefault(kind, set()).add((env.get("gpus", 0), env.get("memory_mb", ""), hashlib.sha256(image).hexdigest()[:8],
                                           network + (f" {','.join(allowed_of(cfg))}" if network == "allowlist" else "")))
        kinds[kind + "#n"] = kinds.get(kind + "#n", 0) + 1
        online = grades_online(d)
        if online:
            graded_online.append((d.name, online))
        if meta.get("data_mb") is None:
            unsized.append(d.name)
        elif env.get("storage_mb") and float(meta["data_mb"]) == float(env["storage_mb"]):
            disk_sized.append(d.name)
        elif float(meta["data_mb"]) == 0 and downloads(d / "environment"):
            zero_but_fetches.append(d.name)
        promised = promised_seconds(said)
        if limits.get("max_agent_seconds") and promised > limits["max_agent_seconds"]:
            overpromised.append((d.name, promised))
        if limits.get("max_build_seconds") and float(env.get("build_timeout_sec", 0) or 0) > limits["max_build_seconds"]:
            over_build += 1
        if limits.get("max_verifier_seconds") and float((cfg.get("verifier") or {}).get("timeout_sec", 0) or 0) > limits["max_verifier_seconds"]:
            over_verify += 1
    enforce = ("Set the network the benchmark's own setting gives the agent: network_mode = \"no-network\" where it runs offline, or "
               "\"allowlist\" with allowed_hosts naming only the hosts its own tools need (Harbor adds the agent's model API "
               "itself). Where the benchmark does let agents use the internet, keep it public and drop the claim or rule")
    if offline:
        problems.append(f"{UNFIT}{len(offline)} tasks (such as {', '.join(offline[:3])}) tell the solver it has no internet or network access, "
                        f"but their task.toml leaves the network public. {enforce}")
    if forbids:
        problems.append(f"{UNFIT}{len(forbids)} tasks (such as {', '.join(n for n, _ in forbids[:3])}) forbid the solver to look things up "
                        f"(\"{forbids[0][1]}\") but leave the network public, so nothing enforces it. {enforce}")
    if invalid:
        problems.append(f"{UNFIT}Harbor rejects the task.toml of {len(invalid)} tasks (such as {invalid[0][0]}): {invalid[0][1]}")
    if codes and len(codes) * 2 > total:
        problems.append(f"{UNFIT}{len(codes)} of {total} tasks are named by a code, not words (such as {', '.join(codes[:3])}). Name each "
                        "task by what it asks, in a few lowercase words joined by hyphens (the kind of task and its subject), unique "
                        "and the same on every run, and keep the benchmark's own ID in task.toml's [metadata] as source_id. A name "
                        "must not reveal what the task hides from the solver")
    if keyed:
        problems.append(f"{UNFIT}{len(keyed)} reference solutions write out the hidden test data the check compares against (such as "
                        + ", ".join(f"{n}, {c} hidden values" for n, c in keyed[:3]) + "). An answer key proves nothing about "
                        "whether a task can be solved: build each solution the way a solver could, from what the solver is given or "
                        "a known solution the benchmark ships, or leave the solution folder empty")
    if unknown:
        problems.append(f"{UNFIT}task.toml sets [environment] keys Harbor does not know, so it ignores them: "
                        + "; ".join(f"{k} (in {len(v)} tasks, such as {v[0]})" for k, v in sorted(unknown.items()))
                        + f". Harbor's own keys are: {', '.join(sorted(known))}")
    keep = limits.get("keep_environments") or {}
    moved = [name for name, digest in environments(out_dir).items() if name in keep and keep[name] != digest]
    if moved:
        problems.append(f"{UNFIT}{len(moved)} tasks' environment/ changed (such as {', '.join(moved[:3])}), though no check named "
                        "it: their images are already built, and a changed environment builds each again, for hours. Leave "
                        "what the adapter writes into environment/ exactly as it was, and change only what the checks name")
    if graded_online:
        name, where = graded_online[0]
        problems.append(f"{UNFIT}{len(graded_online)} tasks' tests reach the network while grading (such as {name}, {where}). A "
                        "grader works offline: whatever lets it download its ground truth lets the agent download it too. Bundle "
                        "what the tests need (ground truth, reference files) into each task's tests/ when the adapter runs, from "
                        f"files listed in {FETCH} where they are only online, and remove every download from the tests. tests/ is "
                        "never shown to the agent. A grader that calls a model to judge is not allowed either")
    if unsized:
        problems.append(f"{UNFIT}{len(unsized)} tasks (such as {', '.join(unsized[:3])}) do not say how much input data their image "
                        "brings in. Write in each task.toml, under [metadata], data_mb: the megabytes its image downloads or "
                        "copies in, added up from the benchmark's own manifests or files (0 when it brings in none), so that a "
                        f"machine with less disk can leave out the tasks it cannot hold. Where those are only online, list them "
                        f"in {FETCH} so that they are fetched for the adapter")
    if disk_sized and len(disk_sized) == total:
        problems.append(f"{UNFIT}every task's data_mb is its storage_mb (such as {disk_sized[0]}): that is the disk a task gets, "
                        "not the input data its image brings in. Add up each task's own input files, from the benchmark's "
                        f"manifests; where those are only online, list them in {FETCH} so that they are fetched for the adapter")
    if zero_but_fetches and len(zero_but_fetches) == total:
        problems.append(f"{UNFIT}every task says its image brings in no data (data_mb = 0), but its environment downloads "
                        f"(such as {zero_but_fetches[0]}): add up the sizes its downloads have, from the files listed in "
                        f"{FETCH} once they are fetched to <source-dir>/{FETCHED}/, and read their size field by its own name")
    if overpromised:
        name, seconds = overpromised[0]
        problems.append(f"{UNFIT}{len(overpromised)} tasks (such as {name}) promise the solver {seconds:g} s, but a trial here stops "
                        f"after {limits['max_agent_seconds']:g} s. State the time a trial really has, never the benchmark's own longer one")
    names = sorted(k for k in kinds if not k.endswith("#n"))
    if names:
        notes.append("resources by category: " + "; ".join(
            f"{k} ({kinds[k + '#n']} tasks): " + ", ".join(f"gpus {g}, memory {m or '-'} MB, image {i}, network {n}"
                                                          for g, m, i, n in sorted(kinds[k], key=str))
            for k in names[:8]))
    if len({x for k in names for x in kinds[k]}) > 1:
        notes.append("the categories differ in image or GPU (above): check in the benchmark's own harness that it gives these "
                     "kinds different tools. If it gives every kind the same tools, a kind with fewer is unfit")
    if over_build:
        notes.append(f"{over_build} tasks allow an image build longer than this index's {limits['max_build_seconds']} s: each image is "
                     "built once before trials, which start from it, so this alone is no reason to make an image smaller")
    if over_verify:
        notes.append(f"{over_verify} tasks allow a verifier longer than this index's {limits['max_verifier_seconds']} s: the screen drops them")
    return problems, notes


def check(adapter_dir: Path, source_dir: Path, work: Path, expected: int | None = None, sandbox: bool = True,
          limits: dict | None = None) -> tuple[list[str], list[str], Path]:
    """Everything that can be checked without a model or an agent: the layout, a run, the tasks it writes,
    and that a second run writes the same ones. Returns the problems, the notes, and the generated tasks."""
    out = work / "tasks"
    problems = structure(adapter_dir)
    if problems:
        return problems, [], out
    ok, said = generate(adapter_dir, source_dir, out, sandbox)
    if not ok:
        return [f"it failed when run: {said or 'no output'}"], [], out
    problems, notes = inspect(out, expected)
    if not problems:
        more, said = fit(out, limits)
        problems, notes = problems + more, notes + said
    if not problems:
        again = work / "again"
        ok, said = generate(adapter_dir, source_dir, again, sandbox)
        first, second = digests(out), digests(again)
        if not ok or first != second:
            changed = sorted(k for k in first.keys() | second.keys() if first.get(k) != second.get(k))
            problems.append(f"a second run did not write the same tasks ({len(changed)} differ, such as {', '.join(changed[:3])}): "
                            "an adapter must write the same output every time")
        shutil.rmtree(again, ignore_errors=True)
    return problems, notes, out
