import math

import pytest

from harbor_master.backends.base import TrialResult
from harbor_master.backends import harbor
from harbor_master.backends.harbor import scored_rewards
from harbor_master.core.config import SuiteEntry
from harbor_master.engine.stages import _evidence, stage_difficulty
from harbor_master.engine.state import CellState
from harbor_master.tasks import load_task
from harbor_master.tasks.model import ScoreContract, score_contract


def test_score_contract_is_opt_in_and_validated():
    assert score_contract({"metadata": {"field": "chemistry"}}) is None
    assert score_contract({"metadata": {"harbor_master": {"primary_reward": "scientific_score",
                                                            "pass_threshold": 0.8}}}) == ScoreContract(
                                                                "scientific_score", 0.8)
    for raw in ({"primary_reward": "score"}, {"primary_reward": "", "pass_threshold": 0.8},
                {"primary_reward": "score", "pass_threshold": math.nan},
                {"primary_reward": "score", "pass_threshold": True},
                {"primary_reward": "score", "pass_threshold": 0.8, "typo": 1}):
        with pytest.raises(ValueError):
            score_contract({"metadata": {"harbor_master": raw}})


def test_scored_rewards_preserves_named_channels_and_applies_threshold():
    contract = ScoreContract("scientific_score", 0.8)
    channels, key, value, threshold, passed, error = scored_rewards(
        {"rewards": {"reward": 0.2, "scientific_score": 0.8, "coverage": 0.93}}, contract)
    assert channels == {"reward": 0.2, "scientific_score": 0.8, "coverage": 0.93}
    assert (key, value, threshold, passed, error) == ("scientific_score", 0.8, 0.8, True, "")

    assert scored_rewards({"rewards": {"scientific_score": 0.79}}, contract)[4] is False
    missing = scored_rewards({"rewards": {"reward": 1.0}}, contract)
    assert missing[4] is False and "did not emit" in missing[5]
    malformed = scored_rewards({"rewards": {"scientific_score": math.nan}}, contract)
    assert malformed[4] is False and "finite number" in malformed[5]
    malformed = scored_rewards(["not", "a", "map"], contract)
    assert malformed[4] is False and "must be a map" in malformed[5]
    assert scored_rewards({"rewards": {"reward": 1.0}})[4] is True
    assert scored_rewards({"rewards": {"reward": 0.99}})[4] is False


async def test_invalid_task_contract_fails_before_starting_harbor(tmp_path, monkeypatch):
    task_dir = tmp_path / "task"
    task_dir.mkdir()
    (task_dir / "task.toml").write_text("[metadata.harbor_master]\npass_threshold = '0.8'\n")

    async def should_not_build(*args, **kwargs):
        pytest.fail("Harbor must validate the score contract before building an image")

    monkeypatch.setattr(harbor, "prebuild", should_not_build)
    result = await harbor.run(task_dir, tmp_path / "jobs", "oracle")
    assert "pass_threshold must be a finite number" in result.contract_error


async def test_oracle_run_uses_the_pinned_score_contract(tmp_path, monkeypatch):
    task_dir = tmp_path / "task"
    task_dir.mkdir()
    (task_dir / "task.toml").write_text(
        '[metadata.harbor_master]\nprimary_reward = "scientific_score"\npass_threshold = 0.8\n')
    received = []

    async def run_once(*args):
        contract = args[-1]
        received.append(contract)
        channels, key, value, threshold, passed, error = scored_rewards(
            {"rewards": {"scientific_score": 0.8, "aux": 0.3}}, contract)
        return TrialResult(passed, value, 0, 0, 0, 0, reward_channels=channels, reward_key=key,
                           pass_threshold=threshold, contract_error=error)

    async def prebuild(_):
        return "", ""

    monkeypatch.setattr(harbor, "prebuild", prebuild)
    monkeypatch.setattr(harbor, "_run_once", run_once)
    result = await harbor.run(task_dir, tmp_path / "jobs", "oracle")
    assert result.passed is True and result.reward == 0.8
    assert received == [ScoreContract("scientific_score", 0.8)]


def _task(workspace, name="t0000"):
    return load_task(workspace.parent / "fake" / "demo-bench" / name, "demo-bench")


async def _difficulty(session, task, monkeypatch, results):
    session.cfg.difficulty.suite = [SuiteEntry(agent="claude-code", model="scoring-test")]
    session.cfg.difficulty.trials = len(results)
    session.cfg.difficulty.max_pass_rate = 0.5
    session.cfg.difficulty.early_stop = False

    async def run_trial(task, entry, index, max_hours=0):
        result = results[index]
        return result

    monkeypatch.setattr(session.backend, "run_trial", run_trial)
    result = await stage_difficulty(session, CellState(1, task=task), task, 0)
    return result


async def test_fixed_threshold_drives_difficulty_and_records_raw_channels(workspace, session, monkeypatch):
    task = _task(workspace)
    task.meta["metadata"]["harbor_master"] = {"primary_reward": "scientific_score", "pass_threshold": 0.8}
    values = [0.79, 0.8, 0.7]
    results = [TrialResult(value >= 0.8, value, 0, 0, 0, 0,
                           reward_channels={"scientific_score": value, "aux": 0.4},
                           reward_key="scientific_score", pass_threshold=0.8) for value in values]

    assert await _difficulty(session, task, monkeypatch, results) == ("ok", "")
    events = [e for e in session.ledger.events if e["type"] == "trial" and e.get("purpose") == "difficulty"]
    assert [e["passed"] for e in events] == [False, True, False]
    assert events[1]["reward_channels"] == {"scientific_score": 0.8, "aux": 0.4}
    decision = next(e for e in session.ledger.events if e["type"] == "decision" and
                    e.get("stage") == "difficulty" and e.get("gate") == "pass_rate")
    assert (decision["passes"], decision["trials"]) == (1, 3)
    assert decision["score_key"] == "scientific_score" and decision["pass_threshold"] == 0.8
    assert decision["score_values"] == values and "pass_score" not in decision
    stage = session.board(task)["stages"][-1]
    assert stage["score_contract"] == "scientific_score >= 0.8"
    assert stage["score_values"] == values
    report_evidence = _evidence(stage)
    assert "score contract scientific_score >= 0.8" in report_evidence
    assert "score values 0.79, 0.8, 0.7" in report_evidence


async def test_simulated_backend_respects_task_score_contract(workspace, session):
    task = _task(workspace, "t0004")
    task.meta["metadata"]["harbor_master"] = {"pass_threshold": 0.0}
    result = await session.backend.run_trial(task, SuiteEntry(agent="claude-code", model="simulation"), 0)
    assert result.passed is True and result.pass_threshold == 0.0


async def test_unconfigured_scored_tasks_keep_best_frontier_behavior(workspace, session, monkeypatch):
    task = _task(workspace, "t0001")
    values = [0.55, 0.8, 0.6]
    results = [TrialResult(False, value, 0, 0, 0, 0) for value in values]

    assert await _difficulty(session, task, monkeypatch, results) == ("ok", "")
    decision = next(e for e in session.ledger.events if e["type"] == "decision" and
                    e.get("stage") == "difficulty" and e.get("gate") == "pass_rate")
    assert decision["passes"] == 1 and decision["trials"] == 3
    assert decision["pass_score"] == 0.8


async def test_missing_configured_channel_is_not_counted_as_a_scientific_failure(workspace, session, monkeypatch):
    task = _task(workspace, "t0002")
    task.meta["metadata"]["harbor_master"] = {"primary_reward": "scientific_score", "pass_threshold": 0.8}
    result = TrialResult(False, 0, 0, 0, 0, 0, contract_error="configured channel is missing")

    assert await _difficulty(session, task, monkeypatch, [result]) == ("drop", "invalid_score_contract")
    decision = next(e for e in session.ledger.events if e["type"] == "decision" and
                    e.get("stage") == "difficulty" and e.get("gate") == "score_contract")
    assert decision["outcome"] == "drop" and decision["reason"] == "invalid_score_contract"
    assert not any(e["type"] == "decision" and e.get("gate") == "pass_rate" for e in session.ledger.events)
    assert session.board(task)["stages"][-1]["trials"] == 0


async def test_trial_infrastructure_error_is_excluded_from_score_denominator(workspace, session, monkeypatch):
    task = _task(workspace, "t0003")
    result = TrialResult(False, 0, 0, 0, 0, 0, error="Harbor did not produce a result")
    assert await _difficulty(session, task, monkeypatch, [result]) == ("drop", "trial_error")
    decision = next(e for e in session.ledger.events if e["type"] == "decision" and
                    e.get("stage") == "difficulty" and e.get("gate") == "trial_error")
    assert decision["reason"] == "trial_error"
    assert not any(e["type"] == "decision" and e.get("gate") == "pass_rate" for e in session.ledger.events)
    assert session.board(task)["stages"][-1]["trials"] == 0
