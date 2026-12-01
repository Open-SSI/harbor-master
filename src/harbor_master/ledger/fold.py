"""Folding events into state: where each task stands, who contributed, how agents scored."""
from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Iterable

@dataclass
class TaskState:
    task_id: str
    benchmark: str
    digest: str = ""
    status: str = "in_progress"  # in_progress | dropped | not_selected | report_ready | accepted | rejected | contested | cut
    stage: str = ""
    reason: str = ""
    passes: int = 0
    trials: int = 0
    cost: float = 0.0
    verdicts: list[dict] = field(default_factory=list)
    accepted_digest: str = ""   # the version that was accepted: a later version of the task does not replace it unseen
    cut_digest: str = ""        # the version the final cut took out: a different version may be curated again
    pass_score: float | None = None   # a scored task's pass mark: the best frontier score of its difficulty run


CUT = ("cut", "restore")     # the verdicts of the final cut, which only the owner or a lead signs


def fold(events: Iterable[dict]) -> dict[str, TaskState]:
    states: dict[str, TaskState] = {}
    for e in sorted(events, key=lambda e: e["time"]):
        tid = e.get("task_id")
        if not tid:
            # Two records describe a whole benchmark at once: what was submitted, and what was selected.
            if e["type"] == "submission":
                for task_id, info in e.get("tasks", {}).items():
                    st = states.setdefault(task_id, TaskState(task_id, e["benchmark"]))
                    st.digest = info.get("digest", "")
                    if st.status == "cut" and st.digest and st.digest != st.cut_digest:
                        # A cut takes out one version. A different one, such as the adapter now writes, is curated
                        # again from the start, and gets in only by its own accept verdict.
                        st.status, st.reason, st.verdicts = "in_progress", "", []
            elif e["type"] == "decision" and e.get("gate") == "ranking":
                for name, _, picked in e.get("ranking", []):
                    st = states.setdefault(f"{e['benchmark']}/{name}", TaskState(f"{e['benchmark']}/{name}", e["benchmark"]))
                    if not picked and st.status == "in_progress":
                        st.status, st.stage = "not_selected", "select"
                    elif picked and st.status == "not_selected":
                        st.status = "in_progress"
            continue
        s = states.setdefault(tid, TaskState(tid, e["benchmark"]))
        s.cost += float(e.get("cost", 0) or 0)
        if e.get("digest"):
            s.digest = e["digest"]
        t = e["type"]
        if t == "decision":
            s.stage = e.get("stage", s.stage)
            if e.get("stage") == "difficulty" and e.get("pass_score") is not None:
                s.pass_score = float(e["pass_score"])
            outcome = e.get("outcome")
            if outcome in ("drop", "not_selected"):
                s.status = "dropped" if outcome == "drop" else "not_selected"
                s.reason = e.get("reason", "")
            elif outcome in ("pass", "fix", "selected") and s.status in ("dropped", "not_selected"):
                s.status, s.reason = "in_progress", ""
        elif t == "trial" and e.get("purpose") in ("difficulty", "benchmark"):
            s.trials += 1
            s.passes += int(bool(e.get("passed")))
        elif t == "repair":
            s.digest = e.get("new_digest", s.digest)
            # the difficulty trials stand: they are run once per task, and a repair does not run them again
        elif t == "report":
            s.status, s.stage = "report_ready", "report"
        elif t == "verdict" and e.get("value") in CUT:
            # The final cut: the owner or a lead takes an accepted task out of the index, or puts it back.
            if e["value"] == "cut" and s.status == "accepted":
                s.status, s.reason, s.cut_digest = "cut", e.get("reason", ""), e.get("digest", s.accepted_digest)
            elif e["value"] == "restore" and s.status == "cut":
                s.status, s.reason = "accepted", ""
        elif t == "verdict" and s.status == "cut":
            s.verdicts.append(e)                        # a cut task stays out until it is restored
        elif t == "verdict":
            s.verdicts.append(e)
            latest: dict[str, dict] = {}                # a reviewer's later verdict replaces their earlier one
            for v in s.verdicts:
                if v.get("digest") == e.get("digest"):
                    latest[v["runner"]] = v
            values = {v["value"] for v in latest.values()}
            if "accept" in values and "drop" in values:
                s.status = "contested"                  # two reviewers disagree: the lead decides
            elif values == {"accept"}:
                s.status, s.accepted_digest = "accepted", e.get("digest", s.digest)
            elif "drop" in values:
                s.status, s.reason = "rejected", e.get("reason_code", "")
            else:
                s.status = "in_progress"                # an older record that sent a task back: no such verdict is given now
    return states


def submitted(events: Iterable[dict]) -> dict[str, dict]:
    """Every submitted task: task id -> its digest, from the per-benchmark submission records."""
    out: dict[str, dict] = {}
    for e in events:
        if e["type"] == "submission":
            out.update(e.get("tasks", {}))
    return out


def abandoned(events: Iterable[dict]) -> dict[str, dict]:
    """The benchmarks that stand dropped: no adapter could be made to pass, a person confirmed another reason (tasks whose
    environments are not public, none that passed the gates), or no task of it was accepted. benchmark -> the latest record
    that says so. A dropped benchmark may be curated again, by anyone: once someone claims it after it was dropped, it is
    no longer dropped, and if that run drops it too, it is dropped again."""
    events = list(events)
    drops: dict[str, dict] = {}
    for e in sorted((e for e in events if e["type"] == "decision" and e.get("stage") in ("adapt", "benchmark") and e.get("outcome") == "drop"),
                    key=lambda e: e["time"]):
        drops[e["benchmark"]] = e
    taken: dict[str, float] = {}            # when each was last claimed for a run, not let go
    for e in events:
        if e["type"] == "claim" and "__benchmark__" in e.get("tasks", []) and not e.get("released"):
            taken[e["benchmark"]] = max(taken.get(e["benchmark"], 0.0), float(e["time"]))
    return {b: e for b, e in drops.items() if float(e["time"]) > taken.get(b, 0.0)}


def credits(events: Iterable[dict]) -> dict[str, dict]:
    out: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    for e in events:
        c = out[e["runner"]]
        c["cost"] += float(e.get("cost", 0) or 0)
        c["tokens"] += int(e.get("tokens_in", 0) or 0) + int(e.get("tokens_out", 0) or 0)
        c["container_seconds"] += float(e.get("container_seconds", 0) or 0)
        if e["type"] == "submission":
            c["submissions"] += len(e.get("tasks", {})) - 1        # one record carries many tasks
        c[{"trial": "trials", "submission": "submissions", "repair": "repairs", "verdict": "verdicts",
           "brief": "briefs", "decision": "decisions"}.get(e["type"], "other")] += 1
    return out


def index_entries(events: Iterable[dict]) -> list[dict]:
    """The accepted tasks, with who accepted each and when. This is the index."""
    events = list(events)
    out = []
    for s in sorted(fold(events).values(), key=lambda s: s.task_id):
        if s.status != "accepted":
            continue
        digest = s.accepted_digest or s.digest          # what was accepted, though a later version was submitted since
        verdicts = [v for v in s.verdicts if v["value"] == "accept" and v.get("digest") == digest]
        if not verdicts:
            continue
        out.append({"task": s.task_id, "benchmark": s.benchmark,
                    "digest": digest, "accepted_by": sorted({v["runner"] for v in verdicts}),
                    "accepted_on": time.strftime("%Y-%m-%d", time.gmtime(max(v["time"] for v in verdicts))),
                    # a scored task is passed at this reward: the best frontier score of its difficulty run
                    **({"pass_score": round(s.pass_score, 6)} if s.pass_score is not None else {})})
    return out


INDEX_FILE = "index.toml"
SIMULATED_HEADER = "# SIMULATED. These tasks were accepted in simulated runs on this machine. None of this is in the index.\n"
INDEX_HEADER = """# The index: the accepted tasks.
#
# Nobody edits this file. It is written from the signed verdicts in the ledger, and
# The ledger check before every push rejects a copy that lists anything those verdicts do not support.
# A task gets in by a contributor's accept verdict, and out by a reject verdict or the final cut.

"""


def index_text(events: Iterable[dict]) -> str:
    import tomli_w
    entries = index_entries(events)
    return INDEX_HEADER + (tomli_w.dumps({"task": entries}) if entries else "# No task has been accepted yet.\n")


def accepted(events: Iterable[dict], benchmark: str) -> list[TaskState]:
    """The tasks of one benchmark that are in the index now."""
    return [s for s in fold(e for e in events if e.get("benchmark") == benchmark).values() if s.status == "accepted"]
