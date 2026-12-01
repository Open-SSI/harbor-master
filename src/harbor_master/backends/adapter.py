"""Having the worker tier write an adapter (DESIGN.md Section 4, stage 2).

The model reads the benchmark's files and returns the adapter's files as text. It has no tool
that writes or runs anything: the code it returns is written out by this module, and run only
by `tasks.adapter`, in a container.
"""
from __future__ import annotations

from pathlib import Path

from .. import skills
from ..core.config import Config
from . import sessions

SKILL = "adapt/write-adapter"
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["files", "task_count", "notes"],
    "properties": {
        "files": {"type": "array", "description": "Complete files, with paths relative to the adapter's package.",
                  "items": {"type": "object", "additionalProperties": False, "required": ["path", "content"],
                            "properties": {"path": {"type": "string"}, "content": {"type": "string"}}}},
        "task_count": {"type": "integer", "description": "How many tasks the adapter will write."},
        "notes": {"type": "string", "description": "What could not be carried over, and what a reviewer should check by hand."},
    },
}


def layout(source_dir: Path, limit: int = 120) -> str:
    """The top of the benchmark's file tree, as a starting point for the model."""
    files = sorted(str(p.relative_to(source_dir)) for p in source_dir.rglob("*") if p.is_file() and ".git" not in p.parts)
    return "\n".join(files[:limit]) + (f"\n... and {len(files) - limit} more files" if len(files) > limit else "")


def harbor_guide(limit: int = 12000) -> str:
    """The parts of Harbor's own adapter tutorial that are about making the tasks (its sections 1 to 3), read from the
    installed Harbor, so that they are the version this machine runs. "" when Harbor does not ship it."""
    try:
        from harbor.cli.adapter_review import _REVIEW_CHECKLIST as tutorial
    except Exception:           # another version of Harbor, or none: the skill's own rules stand alone
        return ""
    start, end = tutorial.find("### 1. Understand the Original Benchmark"), tutorial.find("### 4.")
    if start < 0 or end <= start:
        return ""
    return ("HARBOR'S OWN ADAPTER GUIDE, the parts about making the tasks. Skip what is about pull requests, parity runs, "
            "Harbor's own repository and its datasets: those are not yours to do. Where it says to run the oracle, the "
            "checks do that after you answer.\n\n" + tutorial[start:end].strip()[:limit])


def about(entry: dict) -> str:
    keep = ("id", "name", "version", "released", "github", "license", "task_count", "format", "tasks", "environments")
    return "\n".join(f"{k}: {entry[k]}" for k in keep if entry.get(k) not in (None, "", []))


def write_files(package: Path, files: list[dict]) -> list[str]:
    """Write what the model returned into the adapter's package. Only adapter.py, fetch.txt beside it, and files under
    task-template/ are taken: the entry point and everything outside the package are not the model's to write."""
    written = []
    for f in files:
        rel = Path(f["path"])
        if rel.is_absolute() or ".." in rel.parts or not (rel in (Path("adapter.py"), Path("fetch.txt"))
                                                          or rel.parts[0] == "task-template"):
            continue
        target = package / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f["content"])
        written.append(str(rel))
    return written


def current(package: Path, limit: int = 80_000) -> str:
    """The adapter's files as they stand (adapter.py and its task template), as text for the model that corrects it,
    so that what an earlier round fixed is kept. "" when there is none yet."""
    main = package / "adapter.py"
    if not main.is_file():
        return ""
    files = [main, *([package / "fetch.txt"] if (package / "fetch.txt").is_file() else []),
             *sorted(f for f in (package / "task-template").rglob("*") if f.is_file())]
    parts, used = [], 0
    for f in files:
        try:
            text = f.read_text()
        except UnicodeDecodeError:
            continue
        piece = f"--- {f.relative_to(package)}\n{text}"
        if used + len(piece) > limit:
            parts.append(f"--- {f.relative_to(package)} (left out: too long to show)")
            continue
        parts.append(piece)
        used += len(piece)
    return "\n".join(parts)


def trial_limits(cfg: Config) -> str:
    """What a trial gets here, told to the adapter's writer and to its reviewer alike: a task's instruction states these
    and not a benchmark's larger ones, and that is right, not a change of the benchmark's setting."""
    from ..tasks.environments import machine
    here = machine()
    return (f"An agent works on a task for at most {cfg.difficulty.max_agent_hours:g} hours, and its container gets at most "
            f"this machine's {here['cpus']} CPUs and {here['memory_mb'] // 1024} GB of memory, whatever the task asks for. "
            "Where a task's instruction states the time or the machine the solver has, it states these, never the "
            "benchmark's own larger ones, so that it never promises what a trial does not get. A task that says so keeps "
            "the benchmark's setting.")


async def write_adapter(cfg: Config, entry: dict, source_dir: Path, feedback: str = "", tier: str = "worker",
                        existing: str = "") -> tuple[dict, float, int, str]:
    """One session of the worker tier, or of the frontier tier when the worker's adapter keeps failing.
    Returns its typed reply, what it cost, its tokens, and the skill's tag."""
    skill = skills.load(SKILL)
    from ..tasks.environments import gpu_note
    limits = (f"This index runs each verifier in at most {cfg.triage.max_verifier_seconds} s, on a CPU, and drops a task whose "
              "grading needs longer or a GPU. " + gpu_note() + " " + trial_limits(cfg) + " Write in each task.toml, under "
              "[metadata], data_mb: the megabytes of input data its image downloads or copies in, added up by the adapter's "
              "code from the benchmark's own manifests or files (0 when it brings in none), so that a machine with less disk "
              "leaves out the tasks it cannot hold. Never a guess, and never the disk a task asks for (storage_mb). The "
              "adapter runs with no network: when the sizes or another small file it needs are only online, list each in "
              "fetch.txt beside adapter.py (path \"fetch.txt\"), one per line: its https URL, and if you like a space and "
              "a path. Harbor-Master downloads them before the adapter runs (at most 200 files, 50 MB each), and the "
              "adapter reads each from <source-dir>/.hm-fetched/<path>, where the path is by default the URL's host and "
              "path, such as <source-dir>/.hm-fetched/example.org/data/manifest.json for https://example.org/data/manifest.json."
              " Each task's tests grade with no network: whatever lets them download their ground truth lets the agent "
              "download it too. The adapter copies what the tests need into tests/ (fetched through fetch.txt where it is "
              "only online), and the tests never download. When you correct an adapter, leave what it writes into each "
              "task's environment/ exactly as it is unless a check names it: a changed environment builds every task's image "
              "again, which can take hours.")
    again = ("Earlier versions of the adapter did not pass these checks, the newest last. Return every file again, corrected, "
             "and fix every one of them, not only the newest:\n" + feedback) if feedback else ""
    if feedback and existing:
        again += ("\n\nThe adapter as it stands, which you are correcting: start from it, keep what already works, and change "
                  "what the checks name.\n" + existing)
    reply = await sessions.ask(cfg.tier(tier), skill.system,
                             skill.fill(benchmark=about(entry), layout=layout(source_dir), guide=harbor_guide(), feedback=again, limits=limits),
                             SCHEMA, cwd=source_dir, max_turns=40)
    return reply.data, reply.cost, reply.tokens, skill.tag


FIDELITY = "adapt/check-fidelity"
FIDELITY_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["verdict", "found"],
    "properties": {"verdict": {"type": "string", "enum": ["faithful", "inputs_missing", "setting_changed", "unfit"]},
                   "found": {"type": "string", "description": "The files read, what the benchmark gives and asks, what the tasks do."}},
}


def _category(d: Path) -> str:
    import tomllib
    try:
        meta = tomllib.loads((d / "task.toml").read_text()).get("metadata") or {}
    except (OSError, tomllib.TOMLDecodeError):
        return ""
    return str(meta.get("category") or meta.get("field") or meta.get("type") or "")


def sample(out_dir: Path, n: int = 3, limit: int = 1500, most: int = 6) -> str:
    """A few generated tasks as text: one of each category the tasks name (up to `most`), else spread over the set.
    Each one's instruction, task.toml, environment, test and reference solution."""
    from ..tasks.intake import find_tasks
    made = find_tasks(out_dir)
    first = {}
    for d in made:
        first.setdefault(_category(d), d)
    picked = sorted(first.values())[:most] if len(first) > 1 else (sorted({made[i * len(made) // n] for i in range(n)}) if made else [])
    parts = []
    for d in picked:
        parts.append(f"### {d.name}")
        for rel in ("instruction.md", "task.toml", "environment/Dockerfile", "tests/test.sh", "solution/solve.sh"):
            f = d / rel
            parts.append(f"--- {rel}\n" + (f.read_text(errors="replace")[:limit] if f.is_file() else "(none)"))
        parts.append("--- files: " + ", ".join(sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file())[:30]))
    return "\n".join(parts)


async def fidelity(cfg: Config, entry: dict, source_dir: Path, out_dir: Path, notes: list[str]) -> tuple[str, float, int]:
    """The worker tier reads the benchmark and a few of the tasks, and says whether the tasks are the benchmark's own.
    Returns a problem ("" when they are), the cost and the tokens."""
    skill = skills.load(FIDELITY)
    reply = await sessions.ask(cfg.tier("worker"), skill.system,
                               skill.fill(benchmark=about(entry), notes="\n".join([*notes, trial_limits(cfg)]), tasks=sample(out_dir)),
                               FIDELITY_SCHEMA, cwd=source_dir, max_turns=20)
    verdict, found = reply.data.get("verdict", ""), reply.data.get("found", "")
    said = {"inputs_missing": "the tasks do not give the solver the data, files or tools the benchmark gives it",
            "setting_changed": "the tasks ask something other than the benchmark's own setting",
            "unfit": "the tasks do not ask for what they need, or tell the solver what is not so"}.get(verdict, "")
    return (f"{said}: {found[:1200]}" if said else ""), reply.cost, reply.tokens


JUDGE = "adapt/judge"


async def judge(cfg: Config, entry: dict, source_dir: Path, problems: list[str], notes: str) -> tuple[str, float, float, int, str]:
    """Ask the decision model, Jev, whether the benchmark can be adapted at all, as a typed choice with its probability.
    Returns the choice ("" when it declined), the probability, the cost, the tokens and the skill's tag."""
    from . import jev
    skill = skills.load(JUDGE)
    asked = {g: jev.choice(v["question"], v["criteria"]) for g, v in skill.data.items()}
    state = {"benchmark": about(entry), "files": layout(source_dir, 80), "failures": "\n".join(problems[:12]),
             "worker_notes": notes[:4000]}
    answers, cost, tokens = await jev.decisions(cfg.tiers.decision.model, state, asked)
    answer = answers.get("adaptable") or {}
    choice = answer.get("choice", "") if answer.get("type") == "choice" else ""
    prob = float((answer.get("probabilities") or {}).get(choice, answer.get("confidence") or 0.0)) if choice else 0.0
    return choice, prob, cost, tokens, skill.tag
