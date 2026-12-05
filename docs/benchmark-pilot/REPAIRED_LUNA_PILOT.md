# Repaired GPT-6 Luna MLIP Arena pilots

**Observed:** 2026-12-03, America/Los_Angeles. **Runner:** Harbor Codex
0.163.0. **Purpose:** engineering pilots on two frozen task versions, separate
from the original six-cell athlete feasibility study and from the target
index's formal difficulty panel.

## Frozen cohorts

| Cohort | Task checksum | Trials | Result | Rejection |
|---|---|---:|---:|---|
| v2 | `ef86aa95954293b9550e0e3ddc66e3d4897ca1424fa02d39536241fb5949319d` | 3 | **2/3 (66.7%)** | One geometry distance-grid/cell mismatch. |
| v3 | `c03177e164244f2cadd46780de23b3b918ff37a09038af82884056036753e955` | 3 | **3/3 (100%)** | None. |

Both cohorts completed without runner exceptions or retries. The machine-
readable [sanitized evidence summary](luna-repaired-results.json) contains
each short trial ID, reward, verifier status, duration, task checksum, manifest
hash, and checksums of the original receipts and checksum-audit files. Local
runner directories and authentication configuration are not included.

The v3 task instructions clarify that the agent must preserve each frame's
geometry, save its energy and force arrays before detaching the calculator,
write the extended-XYZ curve, and recompute metrics from the serialized file.
This repairs an output-contract ambiguity; it is not a change to the scientific
tolerance.

## Interpretation boundary

The two checksums identify distinct task versions. Do not combine the results
as 5/6 or add them to the original six-cell denominator. The original Luna
attempts ended in runner/authentication failures before a valid response; they
remain infrastructure attempts. V2 and v3 are valid engineering pilots only,
not the formal Astra/Fable six-trial result.

Under the current maximum of three passes in six trials, the v3 Luna cohort
would consume the full pass allowance by itself and leave no passes for the
other arm. This is a difficulty signal. The formal index owner must decide
whether Luna joins as another arm or replaces an existing arm, and update the
roster, trial budget, and acceptance rule in a versioned protocol. That request
is recorded in the parent [Open-SSI PR #2](https://github.com/Open-SSI/harbor-master/pull/2).

These trials verify reproduction of one fixed Cu₂/MACE-MP(M) curve through the
derived Harbor task. They do not establish MLIP Arena leaderboard parity,
model-to-DFT accuracy, or scientific quality of a new potential. Formal
Astra/Fable runs remain blocked by insufficient Anthropic credit.
