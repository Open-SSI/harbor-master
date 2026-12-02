# CHIPS-FF derived-workflow recipe

Use this recipe only when the requested Harbor task is an explicitly named **derived scientific workflow**. It does not convert CHIPS-FF into a native agent benchmark or replace the shared opt-in guide.

## Preconditions

- Freeze the exact CHIPS-FF source commit and relevant file hashes.
- Pin an official MLearn data release, exact record, attribution/license, model version/checkpoint hash, and model rights.
- Keep the changed estimand explicit: this recipe is one record and one model execution, not paper-scale or leaderboard parity.
- Use the source evaluator's outputs/metrics and tolerances where supported; document each compatibility repair and hash the patched source file.

## Ge-169 MLearn/MACE workflow

The delivered example uses MLearn v2 record `Ge-169` from Figshare article 22721047 v2 / file 40424156 and MACE-MP-0 medium. It generates CHIPS-FF force and stress archives, then scores 36 force components and 9 full-tensor stress entries with the source evaluator. The stress tensor has 6 symmetry-unique terms; the three off-diagonals count twice in the source metric.

The pinned analyzer accepts Voigt-6 stress only, while current MLearn v2 provides 3×3 kbar stresses. The exact patch accepts either representation and keeps the existing `0.1 kbar → GPa` conversion and comparison. Do not silently reshape tensor data or relabel this patch as original-source parity.

## Harbor checks

- Run Harbor schema/lint against the generated task.
- Keep the verifier in `environment_mode = "separate"`; reference predictions/checkpoints stay out of solver reach and solver-submitted pickle files are never loaded.
- Explicitly transfer `/app/artifacts`; verify the manifest in the Oracle receipt.
- Require Oracle reward 1 on the pinned output, no-op reward 0 on missing outputs, and unit tests for wrong values, malformed ZIPs, and tolerance boundaries.
- Run the malformed-output control in Harbor and retain a terminal receipt showing reward 0, verifier rejection, and no runner exception. If a trial is interrupted, retain that attempt as friction evidence and rerun the control before claiming end-to-end coverage.

## Reporting and figure boundary

Report structure/component counts, exact MAEs, source patch, input/model provenance, and Harbor receipts. Do not infer population-level uncertainty from one structure. Use a separate source Table 3 figure for the paper's 104-material summaries. Plot force predictions against DFT with a custom parity panel if the Atlas catalog has no suitable prediction-parity recipe; use a registered paired panel only where its data grammar matches. Export A/B panels independently and in composite, record final PNG/PDF/SVG dimensions and hashes, and visually inspect at intended size.
