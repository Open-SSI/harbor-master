# Request: include GPT-6 Luna in the formal agent panel

**Status:** request for the target-index protocol owner. This Harbor-Master PR
does not change that external protocol or register a benchmark.

I request that `gpt-6-luna` be included as an official agent arm in the formal
difficulty panel for the separately named **MLIP Arena derived Cu₂ workflow**.
The current locked panel uses Astra and Fable for six total trials, with no more
than three passes. The owner will need to decide whether adding Luna expands
the panel or replaces an existing arm, then update the roster, trial budget,
and decision rule in a versioned protocol.

## Pilot evidence and interpretation

Two checksum-frozen Luna cohorts are available in the stacked athlete-evidence
[PR #1](https://github.com/yicao-elina/harbor-master/pull/1):

| Cohort | Harbor task checksum | Result | Interpretation |
|---|---|---:|---|
| Repaired v2 | `ef86aa95954293b9550e0e3ddc66e3d4897ca1424fa02d39536241fb5949319d` | 2/3 passed | One rejection: submitted geometry did not match the source distance grid/cell. |
| Repaired v3 | `c03177e164244f2cadd46780de23b3b918ff37a09038af82884056036753e955` | 3/3 passed | Instructions explicitly preserve each frame's geometry and compute metrics from the serialized ExtXYZ. |

Both cohorts completed without runner exceptions or retries. They are separate
task versions and must not be pooled as 5/6. The v3 result is an ease signal:
if its three trials were counted in the current six-trial panel, they would use
the entire three-pass allowance and leave no passes for the other arm. It is
not a formal difficulty result, and it does not establish that v2 or v3 is the
final task version.

## Requested review

Please decide whether Luna should be a third formal arm or replace an existing
arm, and specify the matching trial count and acceptance threshold. Please
also advise whether the v3 task should be requalified at its current scope or
whether a separately versioned, scientifically broader task is needed. Keep
the existing frozen outcomes attached to their own task checksums; do not relax
verifier tolerances or reinterpret these pilots as leaderboard parity.

The formal Astra/Fable suite has not run: Claude model calls were blocked by
insufficient provider balance. All three benchmark adapters in this PR remain
development proposals; no task archive, signed verdict, or target-index row is
created by merging this source-code PR.
