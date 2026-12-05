# CHIPS-FF in Harbor-Master: source fit and derived workflow

**Disposition:** the pinned CHIPS-FF source has **0 native agent tasks** and no source-scored agent evaluator, so native Harbor parity is unavailable. A separately labeled, source-grounded derived workflow now has **1 Harbor task** for one MLearn v2 Ge-169 record. Its Harbor schema, adapter check, Oracle run, no-op control, and figure pipeline passed the recorded checks. This is a single-record workflow result, not the CHIPS-FF benchmark, its 104-material paper study, or a population-level claim.

For a proposed path from this one-record smoke task to a verifiable agent workflow suite, see the [agent-benchmark design](agent-benchmark-design.md). It treats the upstream MLearn pipeline as a workflow specification and reference implementation, while keeping the derived task's changed estimand explicit.

## Fit boundary and scientific estimand

The pinned CHIPS-FF repository evaluates pretrained machine-learning interatomic potentials (MLIPs). It supplies property workflows, input configurations, scientific references, and software tests, but not agent-facing task instructions, agent submissions, or a task scorer. The source-fit contract therefore remains `native_agent_task_count = 0`, `source_parity = false`, and `registry_eligible = false`; see [adaptation_contract.json](adaptation_contract.json) and the source-only [validation.json](validation.json).

The derived task asks an agent to run CHIPS-FF's MLearn/MACE force and stress workflow on one fixed 12-atom Ge-169 record, then submit the source-formatted force and stress archives. It measures the source force MAE over 36 force components and adds a separate stress MAE over the 9 entries of the source's row-major 3×3 stress comparison. Stress symmetry leaves 6 unique terms; off-diagonal terms appear twice in the source flattening and therefore count twice in that metric. The task changes the estimand to **one record, one pinned model checkpoint, one workflow execution**. It does not measure model ranking, broad materials coverage, agent ability across a task suite, or the paper's full compute/accuracy results.

## Frozen inputs and rights

- CHIPS-FF source: [`usnistgov/chipsff`](https://github.com/usnistgov/chipsff), commit `60a378c4c486138004f5e7a338b8310170c349c6`. The source-only audit records its version/tag mismatch and file hashes in [source_card.json](source_card.json).
- MLearn data: JARVIS Figshare article [22721047, version 2](https://doi.org/10.6084/m9.figshare.22721047.v2), file ID `40424156`, CC BY 4.0, 1,730 records, archive SHA256 `885473d1c3ec03cf6f08303a3072b204813ca7532f850cae1a53f7094ca0775d`. The task includes only the attributed Ge-169 row and records its row/archive hashes in [adaptation.json](../../tasks/chipsff/mlearn-ge169-mace/adaptation.json). The old file URL hard-coded by the source is blocked by a WAF; the current Figshare v2 route is explicit in the task attribution.
- Model: MACE-MP-0 medium, `mace-torch==0.3.14`, checkpoint SHA256 `01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845`, checkpoint license MIT. The image downloads and hash-checks the checkpoint at build time; it is not present in the repository.
- CHIPS-FF source-code license metadata conflict remains unresolved (`LICENSE.rst` terms/caveat versus the setup classifier). The task carries the source license notice; this report is not legal clearance for broader source or asset redistribution.
- Paper: Wines and Choudhary, [“CHIPS-FF: Evaluating Universal Machine Learning Force Fields for Material Properties”](https://doi.org/10.1021/acsmaterialslett.5c00093), online 2025-05-05, issue 2025-06-02. The separate Table 3 figure reproduces source-reported results only; it is not a result of this derived workflow.

## Compatibility repair and task package

The pinned `MLearnForcesAnalyzer` accepts DFT stress only in Voigt-6 form. Current MLearn v2 provides each DFT stress as a 3×3 tensor in kbar. The task's one anchored source patch accepts either 3×3 or Voigt-6, then uses the source's existing `0.1 kbar → GPa` conversion and comparison path. This shape repair is necessary to execute the current official data route; it does not change the force metric or pretend the new 3×3 input was accepted by the unmodified source. Details and output hashes are in the task adaptation manifest.

The generated Harbor package is tracked at [tasks/chipsff/mlearn-ge169-mace](../../tasks/chipsff/mlearn-ge169-mace/). Its `task.toml` uses schema 1.4, `verifier.environment_mode = "separate"`, no-network solver access, and task artifact transfer for `/app/artifacts`. The verifier reads its pinned reference from the separate verifier image and hash-checks it before use; it does not load solver-provided pickle files. The tracked task tree is intended as the deterministic output of [the adapter](../../adapters/chipsff/README.md); `workflow_validation.json` records the tree-manifest and adapter checks.

The exact derived task unit and estimand are listed in [workflow_task_map.csv](derived_workflow/workflow_task_map.csv). Reusable CHIPS-specific guidance is in the [derived-workflow subskill](derived_workflow/derived-workflow-subskill.md); it accompanies, and does not replace, the shared opt-in guide.

## E2E evidence

| Stage | Result | Evidence |
|---|---|---|
| Adapter generation | Pass; one derived task, native source count stays zero | [adapter package](../../adapters/chipsff/), tracked task and `task_tree_manifest.json` |
| Harbor schema / task check | Pass; schema 1.4, separate verifier, `/app/artifacts` handoff | [task.toml](../../tasks/chipsff/mlearn-ge169-mace/task.toml), [workflow validation](derived_workflow/workflow_validation.json) |
| Source evaluator Oracle | Pass; reward 1.0, 12 atoms, 36 force components, force MAE 0.0852831549 eV/Å, 9 stress entries, stress MAE 0.5577934199 GPa | [Oracle receipt](derived_workflow/evidence/harbor_oracle/receipt.json), [evaluation](derived_workflow/evidence/harbor_oracle/verifier-evaluation.json) |
| No-op control | Expected fail; reward 0.0 on missing force archive | [no-op receipt](derived_workflow/evidence/harbor_noop/receipt.json), [evaluation](derived_workflow/evidence/harbor_noop/verifier-evaluation.json) |
| Malformed archive and tolerance | Unit tests pass: malformed ZIP is rejected; tolerance is inclusive at 0.25 and rejects 0.250001 | [focused tests](../../tests/test_chipsff_workflow.py) |
| Harbor malformed-archive control | Completed as expected; reward 0, verifier rejected the non-ZIP archive, no runner exception | [Malformed-control receipt](derived_workflow/evidence/harbor_malformed/receipt.json); first interrupted attempt is retained in the [friction log](FRICTION_LOG.md) |

Oracle and no-op ran on Harbor 0.26.0 with Docker Compose 5.8.1 and Docker 29.5.2 (`linux/arm64`) via Colima. The verifier is isolated and received `/app/artifacts`; the first Oracle attempt exposed that this transfer had to be declared at task level. The actual rewards and run artifacts are retained under `derived_workflow/evidence/`.

## Measured workflow figure

The new [A/B/composite figure](figures/workflow/chipsff_ge169_workflow_figure.png) uses the actual Harbor Oracle output: Panel A is a force-component parity plot; Panel B compares the six symmetry-unique stress terms while the caption explains that the source metric scores all nine tensor entries. It gives counts and MAEs for one structure and shows no confidence interval or population uncertainty. Standalone A and B each have independent render/export paths. Plot Atlas's `paired_dumbbell` recipe supplies the paired stress panel; no registered prediction-parity recipe matched the force panel's data grammar, so that panel is a custom parity plot using Atlas publication styling. The exact Plot Atlas catalog/recipe inspection, final PNG/PDF/SVG sizes and hashes, and final-size visual QA are in [workflow caption](figures/workflow/caption.md) and [workflow QA ledger](figures/workflow/qa_ledger.json).

![Ge-169 one-structure force and stress workflow outputs](figures/workflow/chipsff_ge169_workflow_figure.png)

The separate [Table 3 figure](figures/chipsff_table3_figure1.png) transcribes paper values for 16 models and the 104-material paper set. It has its own caption and [final-size QA ledger](figures/qa_ledger.json); its values are not mixed with the Harbor Oracle result.

## Reproduction

From the repository root, fetch the exact source and build the task deterministically:

```bash
git clone https://github.com/usnistgov/chipsff .work/chipsff-upstream
git -C .work/chipsff-upstream checkout 60a378c4c486138004f5e7a338b8310170c349c6
PYTHONPATH=adapters/chipsff/src python -m chipsff.main \
  --source-dir .work/chipsff-upstream --output-dir .work/chipsff-generated --overwrite
python -m pytest -q tests/test_chipsff_workflow.py
uv run python docs/chipsff/validate_evidence.py --source-dir .work/chipsff-upstream
uv run python docs/chipsff/derived_workflow/validate_workflow.py
```

Render the derived figure with a Plot Atlas checkout (no Atlas path is embedded in the script):

```bash
PLOT_ATLAS_ROOT=/path/to/plot_library \
  python docs/chipsff/figures/workflow/render_workflow_figure.py --panel both
python docs/chipsff/figures/workflow/build_qa_ledger.py
```

The original Harbor run commands and runtime profile are transcribed in [rerun.md](derived_workflow/rerun.md). Current scientific outputs and validator receipts are committed so that review does not require rerunning MACE or Docker.

## Review boundary

This delivery demonstrates a functioning, source-grounded derived Harbor workflow. It does **not** establish native CHIPS-FF agent tasks, parity with the paper or leaderboard, model generalization, broad scientific acceptance, or Harbor index eligibility. Asset/code rights limits and one-structure scope remain explicit. All checks are agent-assisted; they are not NIST author review, legal sign-off, or domain-expert human acceptance.
