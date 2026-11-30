import json


from harbor_master import ledger, tasks
from harbor_master.core import config as config_mod
from harbor_master.engine import Session


def another(workspace, ident, run_id, as_real=True):
    """One more session on the same index, as the `session` fixture makes them."""
    return Session(workspace, config_mod.load(workspace), ident, tasks.read_registry(workspace), simulate=True, as_real=as_real, speed=0,
                   no_input=True, run_id=run_id)


async def test_a_simulated_run_is_sound_leaves_a_small_readable_folder_and_a_rerun_is_rejected(workspace, ident, session):
    await session.run()
    bench, events = session.benches["demo-bench"], session.ledger.events
    # A rejection nobody was there to confirm leaves its task for the next run, with no outcome
    assert bench.selected == 20 and bench.kept + bench.dropped + len(bench.left) == 20
    assert bench.left and all("nobody was there to confirm" in why for _, why in bench.left)
    assert bench.settled == bench.kept + bench.dropped
    assert ledger.verify(workspace) == []
    states = ledger.fold(events)
    assert sum(s.status == "report_ready" for s in states.values()) == bench.kept         # a dropped task gets no report
    assert sum(s.status == "dropped" for s in states.values()) == bench.dropped
    assert sum(s.status == "not_selected" for s in states.values()) == 4
    assert {t for t, s in states.items() if s.status == "in_progress"} == {t for t, _ in bench.left}
    trials = sum(e["type"] == "trial" for e in events)

    files = sorted(p.relative_to(session.run_dir).as_posix() for p in session.run_dir.rglob("*") if p.is_file())
    # no copy of the ledger, no folder per task, no reports. requests.json is there because reports wait for a verdict
    assert files == ["requests.json", "run.json", "session.log", "tasks.jsonl"]
    reports = sorted((workspace / "reports" / "demo-bench").glob("*.md"))    # a report is beside the ledger, where a reviewer
    assert len(reports) == bench.kept                                        # on another machine gets it. One per kept task
    written = {e["location"]: e["report_digest"] for e in events if e["type"] == "report"}
    assert set(written) == {str(p.relative_to(workspace)) for p in reports}
    lines = [json.loads(line) for line in (session.run_dir / "tasks.jsonl").read_text().splitlines()]
    assert len(lines) == bench.selected and all({"task_id", "status", "stages", "digest"} <= set(line) for line in lines)
    summaries = [e for e in events if e["type"] == "decision" and e.get("stage") == "triage" and e["gate"] == "gates"]
    assert len(summaries) == 24                                        # one admission record per task, all gates in it
    assert {"format", "verifier", "reference_solution"} <= set(summaries[0]["value"])
    decision = next(e for e in events if e["type"] == "decision" and e.get("stage") == "difficulty")
    assert "rationale" not in decision and "error" not in decision    # nothing empty is written

    again = another(workspace, ident, "second")
    await again.run()
    assert sum(e["type"] == "trial" for e in again.ledger.events) == trials     # nothing ran a second time
    assert {t for t, _ in again.benches["demo-bench"].left} == {t for t, _ in bench.left}   # those it left are asked again
    assert again.trial_cost == 0 and again.benches["demo-bench"].selected == len(bench.left)
    assert any(kind == "rejected" and "already completed" in text for _, kind, _, text in again.recent)
    assert ledger.verify(workspace) == []

    reports[0].write_text(reports[0].read_text().replace("accept", "reject"))
    assert any("its report was changed after it was recorded" in p for p in ledger.verify(workspace))     # and cannot be edited unseen


async def test_a_benchmark_of_which_no_task_is_accepted_is_dropped(workspace, ident):
    """Once a run is over, the verdict that leaves no task accepted drops the benchmark. Anyone may take it again."""
    from harbor_master import interact
    task_dir = sorted((workspace.parent / "fake" / "demo-bench").iterdir())[-1]
    s = Session(workspace, config_mod.load(workspace), ident, tasks.read_registry(workspace), simulate=True, speed=0,
                no_input=True, run_id="r-none", only=[task_dir.name])
    await s.run()
    status = lambda: ledger.benchmarks.statuses(s.ledger.events, ["demo-bench"])["demo-bench"]["status"]  # noqa: E731
    for task in list(s.ready):
        assert status() != "dropped"                            # a report still waits: nothing is decided yet
        assert "Rejected" in interact.decide(s, task, "reject the verifier is too loose")
    assert s.benches["demo-bench"].kept + s.benches["demo-bench"].dropped == 1
    assert status() == "dropped" and "no task was accepted" in s.benches["demo-bench"].detail
