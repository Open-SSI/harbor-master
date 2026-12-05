# MLIP Arena → Harbor-Master adaptation report

## Outcome

**Native MLIP Arena Harbor-agent task count: 0.** At the pinned source
revision, MLIP Arena scores interatomic-potential models through scientific
workflows. It does not define agent-authored submissions. In addition, this
branch implements one **explicitly derived** Harbor workflow-reproduction
variant, `mlip-arena/homonuclear-cu2-mace-mp`, based on a real source workflow
and its curve evaluator. The derived task changes the estimand; it does not
establish MLIP Arena parity, leaderboard reproduction, model-to-DFT accuracy,
production readiness, or Harbor curation acceptance.

The derived task passed Harbor schema validation, lint, and an actual Harbor
oracle run. The oracle earned reward 1 with zero exceptions; independent
verification accepted all 618 frames and all 16 source-derived metric fields.
No-op and malformed-output controls each earned reward 0 for the expected
verifier reasons. These outcomes validate the task and verifier path only.
The separate request to include GPT-6 Luna in the formal target-index agent
panel, and its checksum-specific pilot interpretation, are in
[`luna-panel-request.md`](luna-panel-request.md); those pilot cohorts are not
formal difficulty results.

## Source card and task mapping

| Item | Pinned or observed value |
|---|---|
| Code repository | [atomind-ai/mlip-arena](https://github.com/atomind-ai/mlip-arena), commit `6239aea513c494aeab237fc96ef133b9b1cc204f` |
| Commit date / package | 2026-06-15 / 0.2.1 |
| Source release | No repository tag matches pinned package 0.2.1; the latest visible tag is older than this commit. |
| Paper | [NeurIPS 2025 Datasets and Benchmarks Track](https://proceedings.neurips.cc/paper_files/paper/2025/hash/bfa45223cc236855dbaa5c468c809896-Abstract-Datasets_and_Benchmarks_Track.html), DOI 10.52202/085713-4410 |
| Live Space | [atomind/mlip-arena](https://huggingface.co/spaces/atomind/mlip-arena), observed revision `1508879571257075528db9522e845605256f6b74`, synced 2026-03-27 and behind the pinned GitHub source |
| Data repository | [atomind/mlip-arena dataset](https://huggingface.co/datasets/atomind/mlip-arena), observed revision `6b66842c34c92ad1f81a90df0d7e64a6e3ad1ca4`; Hub declares Apache-2.0 and reported 1.96 GB |
| Code rights | Apache-2.0 at repository root; selected MACE checkpoint is separately listed as MIT in the pinned model registry |

See `source-manifest.json` for source hashes and rights/access boundaries.

The paper's four perspectives cover asymptotic behavior, stability/reactivity,
distribution shift, and thermodynamic properties. The package runs model
calculators on structures through Prefect tasks/flows, then analyzes and ranks
model predictions. It does not provide a solver-agent instruction, agent
submission interface, agent-scored evaluator, or reference agent response.
The Harbor contract's four components therefore do not map to four source
agent-task families. `task-map.json` and `native-workflow-map.json` preserve the
paper perspectives, leaderboard pages, public task exports, and Harbor counts
as separate rosters: 4, 5, 7, 0 faithful tasks, and 1 explicitly derived
workflow variant.

## Native source-fit audit

The reusable fit audit is `fit_audit.py`, a bounded standard-library
diagnostic. It hashes pinned source files, inventories workflow callables and
the task registry, detects agent-task-shaped files, counts LFS pointers, and
records the fit decision in `fit-audit.json`. The audit result remains:

- Source HEAD matched `6239aea513c494aeab237fc96ef133b9b1cc204f`.
- The checkout had 117 Git-LFS pointer files; the audit did not fetch LFS
  payloads.
- No source `instruction.md`, `task.toml`, `solve.sh`, or task-local `test.sh`
  was found.
- Ten Prefect-decorated callables, including helpers, are scientific workflow
  operations rather than ten agent tasks.
- The active package task registry had five leaderboard pages.
- The audit emitted `native_harbor_agent_task_count=0`,
  `generated_harbor_task_count=0`, `curation_eligible=false`, and
  `production_ready=false`. The separate derived adapter below does not change
  those source-fit facts.
- `tests/test_mlip_arena_fit_audit.py` covers the fit gate and source-pin
  mismatch behavior with filesystem fixtures; it does not validate MLIP
  physics.

## Derived Cu₂ workflow task

The adapter selects the pinned
`mlip_arena/flows/diatomics.py::homonuclear_diatomic` workflow, its paired
`analyze` function, and one MACE-MP(M) checkpoint. It freezes the selected
species at Cu, uses the source-derived 618-point distance grid from 1.188 to
7.378 Å, creates two non-periodic Cu atoms in `[36.89, 36.891, 36.892] Å`, and
computes energies and forces on CPU in float32. The task asks an agent to emit
`CuCu.extxyz` and `metrics.json` for this single curve. The exact units, grid,
checkpoint hash, output contract, and non-parity boundary are machine-readable
in `derived-cu2/benchmark-contract.json`.

The reviewable generated Harbor package is committed under
`tasks/mlip-arena/homonuclear-cu2-mace-mp/`. Its Harbor task configuration
matches the adapter output and its `digest_dir` tree hash is
`329b247f494c4f2a760648647e89f24fbb0b7d4308c8a5f1f296587f14552b95`. The
adapter emits a flat task folder name; only the directory placement changed
to the requested benchmark/task grouping. Task contents are identical, and
the checkpoint is not part of this package.

The separate Harbor verifier recomputes the model reference without reading
submitted values as reference inputs. It checks all atom species, geometry,
cell, PBC, energies, force components, and all 16 source analyzer metric
fields (13 numeric plus the identity fields `name`, `method`, and `npoints`).
Tolerances are `2e-6 Å` for geometry, `1e-4 eV` for energy, and
`2e-4 eV/Å` for force components. The adapter fixture tests check deterministic
generation, source revision/hash pins, overwrite safety, task selection, and
solver/verifier separation.

The task image downloads the 44,422,970-byte official MACE-MP(M) checkpoint at
build time and checks SHA256
`01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845`. The
checkpoint is not checked into Git. Runtime execution is offline. The pinned
base is Python 3.11 slim by digest; task dependencies include Torch 2.6.0,
ASE 3.28.0, and `mace-torch` 0.3.9. A narrow `sitecustomize.py` compatibility
shim enables legacy checkpoint loading only for that known checkpoint and the
installed e3nn constants file, because Torch 2.6 changed the default
`weights_only` behavior expected by this pinned MACE package. Solver-submitted
files are not loaded through this shim.

### Harbor run results

The positive oracle run produced reward 1 with zero trial exceptions. The
independent verifier reported 618/618 frames, maximum geometry error
`9.9838e-9 Å`, maximum energy error `0 eV`, and maximum force error
`4.9977e-9 eV/Å`. It checked all 16 source metric fields (13 numeric and the
three identity fields `name`, `method`, and `npoints`). The verifier's
high-precision reference metrics include:

| Source-derived metric | Reference value |
|---|---:|
| Force sign flips | 1 |
| Force total variation | 36.4095697403 eV/Å |
| Force jump | 0.0710101128 eV/Å |
| Energy difference sign flips | 1 |
| Maximum absolute energy gradient | 32.9180842262 eV/Å |
| Energy jump | 0.00284790993 eV |
| Energy total variation | 10.3517904282 eV |
| Tortuosity | 1.0 |
| Conservation deviation | 0.00357726731 |
| Descending-force Spearman correlation | −0.998715 |
| Ascending-force Spearman correlation | 0.986703 |
| Repulsion-energy Spearman correlation | −1.0 |
| Attraction-energy Spearman correlation | 0.989503 |

`reference-run/verification.json` records these reference values;
`reference-run/metrics.json` records the values recomputed from the serialized
submitted ExtXYZ. Small floating-point differences between them are expected
from ExtXYZ serialization and passed the task's metric comparison.

The no-op control received reward 0 because the submission directory was
missing. The malformed control wrote one frame and received reward 0 because
the verifier expected 618. Both checks completed without trial exceptions.
The first positive oracle attempt also got reward 0 when a separate verifier
could not see `/app/output`; declaring the task artifact transfer fixed that
integration issue. It was not a scientific failure. Full job IDs and hashes
for the accepted run and controls are in `derived-cu2/validation-receipt.json`.

### Supported scientific interpretation

The derived measured curve has a sampled minimum energy of −3.1296878 eV at
2.24140356 Å. The radial force on atom 2, defined as
`(r₂ − r₁)/|r₂ − r₁| · F₂`, changes sign between 2.23137116 and 2.24140356 Å;
positive values point atom 2 away from atom 1. These are outputs from one fixed
MLIP and one element pair. There are no replicates or uncertainty estimates,
and no DFT comparison. The full benchmark's multi-element aggregation, model
family ranking, other scientific perspectives, and leaderboard selection
behavior are not reproduced. The task remains `production_ready=false`,
`curation_eligible=false`, and `upstream_parity_established=false`.

## Rights, data access, and compute boundary

The source repository is Apache-2.0, with third-party BSD-3-Clause notices in
some adapted modules. The Hugging Face dataset page declares Apache-2.0, but
its payload was not downloaded; its viewer could not stream a heterogeneous
atom-cell field. The source checkout had 117 Git-LFS pointer files, and source
model rights vary by registry entry. The selected checkpoint is separately
recorded as MIT. No upstream raw dataset or model weights are checked into
this branch. The one 618-frame reference trajectory is newly generated by the
derived task and is included to make the plotted result auditable.

The derived task is bounded to 2 CPUs, 4096 MB memory, 4096 MB storage, no GPU,
and no runtime network. This does not establish throughput for the broader
MLIP Arena workflows, which use Slurm/Dask and in some examples GPU-backed
jobs.

## Friction log

`friction-log.md` records the source/task mismatch, model-load change, Harbor
schema/runtime fixes, verifier artifact transfer issue, Docker plugin
discovery, figure typography/export iterations, and each resolution. In
particular, the source-fit gate continues to report zero native agent tasks;
the added Cu₂ unit remains explicitly derived.

## Figures

**Figure 1** is the source-fit schematic comparing paper perspectives with
the Harbor task contract. It contains no measured outcomes. The Atlas
illustrated-schematic guide and recipe catalog were checked. The geometry is a
two-panel card grammar because the biology-specific registered schematic does
not match this taxonomy map. Its full-size PDF/PNG audit is in the existing
`figure-qa.json` and `figure-validation.json`; its failed SVG remains
documented and excluded.

**Figure 2** is a separate quantitative figure from the derived task's actual
618-frame Harbor oracle output. It plots potential energy and radial force
against Cu–Cu distance for one pinned MACE-MP(M) model and one element pair.
The closest Atlas grammar is the registered `timecourse` ordered x–y series;
we inspected its catalog entry, render recipe, and API and used
`plot_atlas.timecourse` with `markers=False` and no uncertainty band. The
palette role is `nature_steered_dynamics` / `ml_global` (`#337FB0`). Typography
follows the Atlas publication contract: Arial/fallback, 11.5 pt axis titles,
10.5 pt ticks, 12.5 pt panel letters, 1.15 pt spines, and no decorative grid.
`derived-cu2/figure-caption.md` gives the full interpretation boundary.

The Figure 2 PNG and PDF pass final-size review at 8.5 × 6.2 in. The PDF is
vector-only with embedded Arial fonts and was rasterized through macOS Quartz
at 2550 × 1860 px. The attempted SVG was rasterized at that size but Quartz
substituted serif text for Arial; it was removed. The QA ledger includes this
failed SVG check and inventories only the passing PNG and PDF. Two renders in
the recorded local stack yielded matching PNG/PDF hashes; no cross-environment
hash identity is claimed. The exact Python, Matplotlib, NumPy, SciPy, Pillow,
macOS, backend, palette, and Atlas checkout are in
`derived-cu2/figures/render-environment.json`.

## Reproduction commands

From the Harbor-Master checkout, with the pinned upstream source checkout at
`/path/to/mlip-arena-at-6239aea`:

```bash
/Users/yicao/.local/bin/uv run python docs/mlip-arena/fit_audit.py \
  --source-dir /path/to/mlip-arena-at-6239aea \
  --output docs/mlip-arena/fit-audit.json

PYTHONPATH=adapters/mlip-arena-cu2/src /Users/yicao/.local/bin/uv run python -m mlip_arena_cu2.main \
  --source-dir /path/to/mlip-arena-at-6239aea \
  --output-dir .work/generated-mlip-tasks

/Users/yicao/.local/bin/uv run pytest -q tests/test_mlip_arena_fit_audit.py tests/test_mlip_arena_cu2_adapter.py
/Users/yicao/.local/bin/uv run harbor lint .work/generated-mlip-tasks/mlip-arena-homonuclear-cu2-mace-mp
```

The accepted Docker oracle command used the local plugin config and Colima
socket:

```bash
DOCKER_CONFIG=.work/mlip-arena-docker-config \
DOCKER_HOST=unix:///Users/yicao/.colima/automat/docker.sock \
/Users/yicao/.local/bin/uv run harbor run \
  -p .work/generated-mlip-tasks/mlip-arena-homonuclear-cu2-mace-mp \
  -a oracle -o .work/mlip-arena-harbor-jobs \
  --job-name mlip-arena-cu2-oracle-rerun --yes -n 1
```

Use Harbor `nop` for the missing-output negative control. The malformed-output
control used an isolated temporary task copy whose solver emitted one frame;
its verifier receipt is retained in `derived-cu2/reference-run/`. After the
completed recorded runs, no further container builds were made so the shared
8-GiB Colima runtime could serve the parallel CHIPS-FF adaptation.

Extract the checked-in Harbor reference and regenerate Figure 2 with:

```bash
python3 docs/mlip-arena/derived-cu2/extract_curve.py \
  --input docs/mlip-arena/derived-cu2/reference-run/CuCu.extxyz \
  --output docs/mlip-arena/derived-cu2/curve.csv \
  --receipt docs/mlip-arena/derived-cu2/extraction-receipt.json

PYTHONPATH=/Users/yicao/.codex/.chatgpt-projects/g-p-6aa88e35293481918a7b8159df39d546/plot_library/src \
  python3 docs/mlip-arena/derived-cu2/render_curve.py \
  --output-dir /tmp/mlip-cu2-render
```

Render into a second directory to check same-environment repeatability. For
the PDF, `pdfinfo`, `pdffonts`, and `pdfimages -list` check page size, embedded
fonts, and vector content; `sips -s format png -z 1860 2550` renders it at
final placement size for visual comparison with the PNG. The committed
environment reproduces the same hashes; other fonts/renderers may produce
different bytes.

## Acceptance boundary

The source audit, adapter tests, and Harbor receipts are agent-assisted
evidence, not human domain sign-off. The source-native fit result is zero
agent tasks. The derived task proves only that the explicitly changed,
single-model workflow variant has a valid Harbor schema and a working
submission verifier. No original MLIP Arena parity or formal Harbor
curation/index acceptance is claimed.
