# MLIP Arena → Harbor-Master source-fit report

## Decision

**No faithful Harbor agent tasks were generated (count: 0).** At the pinned upstream revision, MLIP Arena evaluates interatomic-potential models through scientific workflows; it does not define tasks in which an AI agent produces the submission graded by the benchmark. Converting its model leaderboard into an agent benchmark would change the measured target. The correct Harbor-Master outcome under the adaptation SOP is a source-fit hold, not a task package marked accepted.

This branch completes the end-to-end source audit, task-family mapping, reproducible fit gate, friction record, and publication figure. It does not claim a successful numerical reproduction or formal Harbor curation admission.

## Source card

| Item | Pinned or observed value |
|---|---|
| Code repository | [atomind-ai/mlip-arena](https://github.com/atomind-ai/mlip-arena), main at 6239aea513c494aeab237fc96ef133b9b1cc204f |
| Commit date / package | 2026-06-15 / 0.2.1 |
| Release tag | The pinned source has no matching version tag; the latest visible repository tag is older than package 0.2.1. |
| Paper | [NeurIPS 2025 Datasets and Benchmarks Track](https://proceedings.neurips.cc/paper_files/paper/2025/hash/bfa45223cc236855dbaa5c468c809896-Abstract-Datasets_and_Benchmarks_Track.html), DOI 10.52202/085713-4410 |
| Live Space | [atomind/mlip-arena](https://huggingface.co/spaces/atomind/mlip-arena), observed revision 1508879571257075528db9522e845605256f6b74; visible sync was 2026-03-27, behind the pinned GitHub main revision. |
| Data repository | [atomind/mlip-arena dataset](https://huggingface.co/datasets/atomind/mlip-arena), observed revision 6b66842c34c92ad1f81a90df0d7e64a6e3ad1ca4; Hub declared Apache-2.0 and reported 1.96 GB. |
| Code license | Apache-2.0 at repository root. Some adapted workflow modules contain separate BSD-3-Clause notices. |
| Checkpoints | Not included; model registry records distinct, mixed, and blank license entries, and some checkpoints require authenticated or gated access. |

See source pins and hashes in source-manifest.json.

## Scientific contract and Harbor mapping

The paper's primary target is the behavior of a machine-learning interatomic potential under physical and chemical evaluation. Its four perspectives cover asymptotic behavior, stability/reactivity, distribution shift, and thermodynamic properties. The package invokes model calculators on atomic structures through Prefect task/flow orchestration. Its task README defines a Prefect task as one operation on one input structure that produces a sample.

The Harbor task contract instead needs a solver-agent instruction, solver-visible task inputs/tools, a verifier grading the agent's submission, and an agent reference solution. The source supplies model and structure workflows, plus analysis and ranking of model outputs. It does not supply an agent response schema or task-local verifier/reference response. The four requirements therefore map as follows:

| Harbor component | Source evidence | Result |
|---|---|---|
| Solver instruction and requested output | Workflow usage docs for a researcher running a selected potential; no solver-agent request/response schema | Absent |
| Task-scoped inputs and tools | ASE structures, calculators, Prefect workflows and data repositories | Different unit; not packaged per agent task |
| Evaluator for agent submission | Scientific analysis and leaderboard code for model predictions/physical behavior | Different target |
| Reference agent solution | MLIP checkpoints and reported model results | Absent; these are evaluated systems/results |

See task-map.json for the four paper families and native-workflow-map.json for the actual package operations. The count discrepancy is preserved: 4 paper perspectives, 5 currently registered leaderboard pages, 7 public task exports in the package README, and 0 Harbor agent tasks. These source layers are not interchangeable task rosters.

## Adapter and evaluator validation

The reusable fit audit is docs/mlip-arena/fit_audit.py. It is a bounded, standard-library diagnostic, not a Harbor adapter. It hashes the pinned source files, inventories the source task functions and task registry, detects task-shaped files, counts Git-LFS pointers, and records the source-fit decision. The committed result is fit-audit.json.

Validation record:

- Pinned GitHub source HEAD matched 6239aea513c494aeab237fc96ef133b9b1cc204f.
- The checkout had 117 Git-LFS pointer files; LFS payloads/checkpoints were not fetched.
- No source instruction.md, task.toml, solve.sh, or task-local test.sh was found.
- Ten Prefect-decorated callables were found, including helper operations; this is not ten agent tasks.
- The active package task registry contained five leaderboard pages.
- The audit emitted native_harbor_agent_task_count=0, generated_harbor_task_count=0, curation_eligible=false, and production_ready=false.
- No Harbor task schema, oracle, no-op, malformed-submission, Docker build, or evaluator-parity run was attempted because no faithful task was emitted. Reporting those as passes would be misleading.
- tests/test_mlip_arena_fit_audit.py exercises the source-fit gate and pin mismatch behavior with filesystem fixtures. It does not validate MLIP physics.

## Rights, data access, and compute boundary

The GitHub code is Apache-2.0, with module-level third-party notices that must remain if code is copied. The Hugging Face dataset page also declares Apache-2.0, but the dataset payload was not downloaded. At review time the dataset viewer could not stream a field whose atom-cell value changed JSON type. The dataset and the GitHub repository are separately pinned.

Model checkpoint rights are separate from the code license. The model registry lists varied license terms and blank license fields; the README also notes that Fairchem model downloads may require Hugging Face authentication/gated access. No checkpoint or raw result data was copied into the repository.

Upstream examples use Slurm/Dask and GPU-backed runs; one README example requests 64 GB memory and parallel jobs. The current submit script defines multiple flows while only one flow is invoked in its active main path; other benchmark folders use separate scripts or notebooks. This package contains no measured throughput, full workload run, or cross-evaluator comparison.

## Friction and resolution

The adaptation friction and how it was handled are itemized in friction-log.md. The main resolved issue is the overloaded word “task”: the upstream Prefect task is a scientific operation, while Harbor expects an agent-response task. The fit gate now classifies the scored entity before task generation and keeps the count at zero when those targets do not align.

## Figure

Figure 1 is a source-fit schematic rather than a model performance chart. It maps the paper's four scientific evaluation perspectives and the Harbor four-part task contract; it contains no synthetic or experimental outcomes. The caption and provenance are in figure-caption.md.

The Plot Atlas catalog and panel registry were inspected. Its `tcell_schematic` entry point and `plot_atlas.schematics.tcell_mechanism` recipe were reviewed along with the illustrated-schematic guide; the biology-specific examples do not match this taxonomy-to-task-contract comparison, so the figure uses a purpose-built two-panel card grammar. It follows the Atlas guidance for a clear workflow, semantic cards, title hierarchy, and a full-size label audit. It is 7.1 × 4.7 in at manuscript width with 12.5 pt panel letters, 11.5 pt panel titles, and 10 pt subtitles. The delivered vector master is PDF 1.4 with embedded fonts and no raster images; the SVG export failed the macOS Quartz rendering check and was removed from the deliverable.

The machine-readable final-size visual audit is figure-qa.json. It records the reference rendering environment, including macOS, Python, Matplotlib, NumPy, Pillow, FreeType, and SHA256 fingerprints for the selected system Arial fonts. In that environment the PNG and PDF regenerate byte-for-byte to their committed hashes. figure-validation.json records committed file hashes, PNG resolution and dimensions, PDF page size and vector/font properties, the two-panel visual QA status, and repeat-render pixel checks. When the runtime or fonts differ, the validator checks decoded pixels and the committed asset hashes instead of claiming cross-environment byte identity. The PNG was inspected at original resolution; the PDF was rasterized through macOS `sips` at 2130 × 1410 px and visually compared with the PNG.

## Reproduction commands

From the Harbor-Master repository root, with the pinned GitHub checkout available locally:

1. Run the fit audit with Python 3.11 or later: `uv run python docs/mlip-arena/fit_audit.py --source-dir /path/to/mlip-arena-at-6239aea --output docs/mlip-arena/fit-audit.json`.
2. Run focused tests: uv run pytest tests/test_mlip_arena_fit_audit.py.
3. For byte-identical regeneration, use the reference macOS environment recorded in figure-qa.json (Python 3.9.6, Matplotlib 3.9.4, NumPy 2.0.2, Pillow 11.3.0, FreeType 2.6.1, and the recorded Arial font hashes): `MPLBACKEND=Agg /usr/bin/python3 docs/mlip-arena/render_source_fit.py --output-dir docs/mlip-arena/figures`.
4. Validate artifact hashes, final dimensions, PDF structure and embedded fonts, panel QA, rejected SVG exclusion, and repeat rendering: `MPLBACKEND=Agg /usr/bin/python3 docs/mlip-arena/validate_figure.py --deterministic-repeat`.
5. Recheck the PDF using the macOS Quartz renderer: `sips -s format png -z 1410 2130 docs/mlip-arena/figures/source-fit.pdf --out /tmp/source-fit-pdf-review.png`; inspect that raster at original resolution. `pdfinfo` and `pdffonts` confirm a 7.1 × 4.7 in single-page PDF with embedded Arial faces. The attempted SVG is excluded and recorded as failed in figure-qa.json.

The source checkout used to create this report was kept under the ignored .work directory and is not required in Git.

## Human acceptance boundary

The agent-assisted audit establishes the source-task mismatch. It is not a domain-expert sign-off and does not mark the benchmark as formally accepted/rejected by an index owner. A faithful agent benchmark would require a separately specified agent setting, instructions, task-local verifier, and reference agent response; that would be a new evaluation target and needs an explicit design decision before implementation.
