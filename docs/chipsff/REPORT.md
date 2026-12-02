# CHIPS-FF → Harbor-Master source-fit assessment

**Status: source audit and evidence packaging complete; faithful Harbor adaptation not eligible at the source-fit gate.** The pinned CHIPS-FF release evaluates pretrained machine-learning interatomic potentials (MLIPs). It does not provide a scored agent-task setting. This branch therefore generates **zero Harbor tasks**, performs no evaluator-parity or difficulty run, and does not claim successful E2E adaptation.

## Decision

Harbor-Master's adaptation contract requires a source task instruction, solver-visible inputs/tools, an evaluator for a submission, and reference solution work. The pinned CHIPS-FF repository and paper supply materials-property workflows, MLIP evaluations, and software tests, but no task-level agent instructions, agent submission evaluator, or agent reference submissions. Recasting a 104-material model-evaluation workflow as an agent task would change the evaluated system and estimand. Treating the package's unit tests as benchmark tasks would change its purpose and difficulty.

The source-fit gate result is therefore:

| Field | Result |
|---|---|
| Native agent tasks in the pinned source | 0 |
| Harbor tasks generated | 0 |
| Adapter package | Not created; creating a zero-task or refusal adapter would not be a functioning Harbor adapter |
| Source-evaluator parity | Not evaluated |
| Harbor oracle/no-op controls | Not run; no source-faithful task exists to run |
| Scientific acceptance or index admission | Not evaluated |
| Reusable source audit, rights map, task-unit inventory, friction log, and attributed figure | Delivered in this evidence package |

This conclusion follows the fit gate now recorded in the shared adaptation SOP and runtime adaptation skill: distinguish a source-scored agent task from a scientific model/workflow unit, and stop before inventing tasks when no native agent interface/evaluator exists.

## Pinned source and rights

- Repository: [usnistgov/chipsff](https://github.com/usnistgov/chipsff), reviewed at commit `60a378c4c486138004f5e7a338b8310170c349c6` (2025-02-06).
- The repository's `setup.py` says version `2024.11.30`, but the tag `v2024.11.30` points to earlier commit `7cae8a2f716f9942f55c807eaa61ce19b289522a`. The reviewed commit and important file hashes are recorded in [source_card.json](source_card.json).
- The source code's [`LICENSE.rst`](https://github.com/usnistgov/chipsff/blob/60a378c4c486138004f5e7a338b8310170c349c6/LICENSE.rst) contains NIST terms of use and a caveat that foreign copyright may apply, while `setup.py` separately declares an MIT license classifier. That mismatch is unresolved; this report does not infer a blanket MIT grant. The paper is open access under CC-BY 4.0. JARVIS data and individual MLIP weights/checkpoints have their own rights and access conditions; those were not established by the repository code license and no such assets are copied here.
- Primary paper: Wines and Choudhary, [“CHIPS-FF: Evaluating Universal Machine Learning Force Fields for Material Properties”](https://doi.org/10.1021/acsmaterialslett.5c00093), online 2025-05-05; issue date 2025-06-02. The study reports 16 MLIPs on a 104-material set and force-prediction evaluation on close to two million atomic structures.
- The paper Table 3 reports MAE and total computational time per CPU for the 104-material property calculations. The linked [NIST JARVIS-Leaderboard CHIPS-FF page](https://pages.nist.gov/jarvis_leaderboard/Special/CHIPS_FF/) lists ten property-prediction dataset entries and describes its metric separately. The live leaderboard is a distinct, updating source and is not substituted for the frozen paper values.

See [task_map.csv](task_map.csv) for exact JARVIS leaderboard URL slugs and descriptive source inventory rows. Rows for paper study tables, workflow configs and pytest functions are expressly not presented as native task IDs.

## Four-part source audit

| Harbor adaptation component | Source evidence | Fit result |
|---|---|---|
| Solver instruction | The README describes configuration parameters and package capabilities. Example JSON files provide run settings for relaxation, E–V fitting, elasticity, phonons, defects, surfaces, interfaces, MD/RDF, force comparison and scaling. | No agent-facing instruction or task answer format. |
| Solver-visible inputs/tools | The code uses ASE, JARVIS-Tools and calculator backends. Example configs reference JARVIS IDs and calculator names. Structures/reference data and MLIP checkpoints are external or model-specific. | Partial inputs exist, but no complete frozen Harbor task image/input bundle or rights-cleared model roster was established. |
| Evaluator | The paper compares computed properties with JARVIS-DFT references and reports property metrics; the repository has `tests/test_run_chipsff.py` with 14 package test functions. | No agent submission evaluator. The pytest functions are software tests with a few broad assertions, not benchmark grading for agents. |
| Reference solution | Published MLIP outputs and results are model predictions and summary metrics. | No agent-authored reference submissions. |

The paper's units are model × structure × property calculations and force-prediction rows. The JARVIS-Leaderboard entries score property-prediction models. Neither is, as released, an LLM/agent task suite. The source code has nine example JSON configurations, not nine benchmark tasks.

## Reported-results figure

Figure 1 is a source-results display, not a Harbor adaptation result. It transcribes Table 3 values from the CC-BY paper. Panel A prints raw MAEs; color maps each value to its within-property rank because the columns have different units. Panel B shows the source-reported per-CPU total time on a log scale. The publication reports no uncertainty for these aggregate values, and the figure does not infer one.

The standalone panel scripts [panel_a.py](figures/panel_a.py) and [panel_b.py](figures/panel_b.py) export PNG/PDF/SVG independently. [render_table3.py](figures/render_table3.py) composes them into the two-panel figure. Plot Atlas's `clustered_heatmap` was not used as the underlying grammar: its registered semantics are clustered similarity/expression matrices, while CHIPS-FF columns have different physical units and source-defined model order. The figure instead uses source-order rows, a labeled within-property rank fill and exact values. Atlas typography, palette and publication styling are reused.

![Published CHIPS-FF Table 3 metrics and per-CPU compute time](figures/chipsff_table3_figure1.png)

Caption: [figures/caption.md](figures/caption.md). All nine exported raster/vector files (standalone A/B and composite) are inventoried in [figures/qa_ledger.json](figures/qa_ledger.json), with separate A/B checks for axis and tick spacing, long labels, colorbar, annotation collisions and final export geometry.

## Reproduction and validation

The evidence validator uses only the Python standard library and verifies the pinned source SHA256 inventory, source-unit counts, file inventory and figure exports. It does not claim that the upstream scientific suite was executed.

```bash
git clone https://github.com/usnistgov/chipsff .work/chipsff-upstream
git -C .work/chipsff-upstream checkout 60a378c4c486138004f5e7a338b8310170c349c6
python3 docs/chipsff/validate_evidence.py --source-dir .work/chipsff-upstream
```

Render all figure files with the user's Plot Atlas environment:

```bash
PLOT_ATLAS_ROOT=/Users/yicao/Documents/ARC/resourses/plot_library \
  /Users/yicao/Documents/ARC/resourses/plot_library/.venv/bin/python \
  docs/chipsff/figures/panel_a.py
PLOT_ATLAS_ROOT=/Users/yicao/Documents/ARC/resourses/plot_library \
  /Users/yicao/Documents/ARC/resourses/plot_library/.venv/bin/python \
  docs/chipsff/figures/panel_b.py
PLOT_ATLAS_ROOT=/Users/yicao/Documents/ARC/resourses/plot_library \
  /Users/yicao/Documents/ARC/resourses/plot_library/.venv/bin/python \
  docs/chipsff/figures/render_table3.py
```

Validation report: [validation.json](validation.json). The raster exports were visually opened at publication size; SVG files were parsed as XML and PDF page geometry/text extraction were checked. These are figure/package checks, not CHIPS-FF scientific reruns.

## Friction and review boundaries

[FRICTION_LOG.md](FRICTION_LOG.md) records the tag/version mismatch, scientific-unit mismatch, rights separation, JARVIS slug distinction, static-paper versus live-leaderboard separation, external asset/resource limits, plot-grammar choice, and citation verification. The only valid next step toward agent evaluation is a separately authorized, newly named agent-workflow benchmark definition with frozen instructions, inputs, evaluator, reference outputs, asset rights, tolerances and resource envelope. That would not be CHIPS-FF model-performance parity.

All checks here are agent-assisted source and artifact checks. They do not constitute NIST author review, legal sign-off, domain-expert acceptance, or Harbor index owner approval.
