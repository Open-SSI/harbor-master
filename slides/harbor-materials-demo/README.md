# Harbor for computational materials & chemistry

A 27-slide, English Slidev demo for Yi Cao's materials/chemistry domain-owner perspective. All slide copy, controls, accessibility labels and presenter notes are in English. The main talk has 23 slides, followed by 4 technical/source appendices. Expected presentation time: 20–25 minutes including interaction.

## Open the demo

From this folder:

```bash
npm ci
npm run dev
```

Open <http://localhost:3057>. Presenter notes: <http://localhost:3057/presenter/1>. Overview: <http://localhost:3057/overview/>. Slidev 53.2.1 and the lockfile are pinned. The project was built and reviewed with Node 26.8.1 / npm 11.19.0. A double-click launcher is supplied as `START.command`.

The development server binds localhost. The demo has no runtime API keys, paid agent calls, Docker execution or Slurm submission. Reference figures and theme assets are served locally. External source links are optional.

## Demo script

| Page | Interaction | Suggested explanation |
| --- | --- | --- |
| 5 | Switch CHIPS-FF / MLIP Arena | Original sources score MLIPs, with zero native agent tasks; the new tasks explicitly change the estimand to a bounded workflow reproduction. |
| 8 | Choose benchmark, actor and stage; Next / Previous / Reset | Follow the complete task contract, artifact handoff and independent verifier. This is a step-by-step replay, not a live container. The human path is proposed. |
| 9–10 | Read retained scientific figures | Explain force/stress errors relative to DFT versus curve consistency relative to a fixed model. |
| 11 | Switch benchmark and oracle / nop / malformed; move the tolerance slider | Recorded positive/negative controls show binary reward. The slider is an explicitly simulated single-gate what-if, not a new experiment. |
| 12 | Read the frozen athlete configuration | See the Qwen 3.5 4B Harbor command, concurrency 1, no retries and task timeouts. The Luna cells have no valid score because the current workspace-managed policy configuration blocked the runner. |
| 14 | Click any actor × task result | Inspect one pass, three Qwen verifier rejects, and the two unscored Luna cells. Runtime, tokens, artifact completeness and the CHIPS scientific metrics stay separate. |
| 15–16 | AutoMat evidence update | Selected real AutoMat agent results, then the latest long-run TIMEOUT / HOLD outcome. |
| 20 | Switch material / task / failure / budget axes | All generalization matrix cells are planned, not measured. Existing single-case controls are shown separately. |
| 21–23 | Contribution, roadmap and discussion | Review the domain-owner contribution, dependency roadmap, Luna access and difficulty / human-baseline next steps. |

The original JHU masthead expands each section into per-slide substeps, with a top progress line and previous/next pager. Its JHU wordmark is the source asset. The chapter rail and agenda links navigate directly. Arrow keys change slides. Controls handle their own keyboard focus. `P` opens presenter view. Speaker notes contain English explanations, transitions and per-slide source details. The short route is pages 1, 2, 5, 8, 11, 14, 20, 22, 23.

## Build and share

```bash
npm run build
npm run preview
```

The production build is `dist/` and uses hash routing. `npm run preview` serves it at <http://127.0.0.1:3057/#/1> after stopping the dev server on that port. Alternatively serve the build on a different local port:

```bash
python3 -m http.server 3058 --directory dist --bind 127.0.0.1
```

Then open <http://127.0.0.1:3058/#/1>. Serve over HTTP; opening `dist/index.html` directly as `file://` is not supported by the JavaScript module runtime. No remote deployment is created by this task. The production build includes presenter notes, so review them before public distribution.

## Reuse

- `layouts/default.vue`, `style.css`, `styles/content.css`: JHU shell and editable layouts, using the original briefing geometry.
- `components/ProgressTrack.vue`: the original JHU logo masthead, expanding section/substep rail, progress and pager.
- `styles/jhu-reference.css`: unchanged original JHU stylesheet, with Harbor-specific extensions kept separately.
- `components/TrackTabs.vue`, `RoadmapTrack.vue`, `JhuStepExplorer.vue`, `CoverLattice.vue`: reused/adapted original JHU components.
- `data/progress.ts`, `data/actors.ts`, `data/deck.ts`: Harbor-specific content for those reusable components.
- `components/HarborCover.vue`: cover layout and decorative lattice reused from the JHU briefing.
- `ContractCompare.vue`: source-to-derived task comparison.
- `BenchmarkPipeline.vue`: six-stage E2E explainer, optional `initialBenchmark` and `initialActor` props.
- `ScoreExplorer.vue`: fixed Oracle / negative-control outcomes and separate simulated tolerance check.
- `PilotExplorer.vue`: six-cell athlete matrix with task-specific results, runner-reported cost fields and explicit infrastructure exclusions.
- `CoverageExplorer.vue`: proposed generalization design axes.

Use ContractCompare, BenchmarkPipeline, ScoreExplorer, PilotExplorer or CoverageExplorer on a slide. Their inputs and scope labels are embedded with the case so a benchmark switch updates its scientific interpretation together with the view. Update measured outcomes from frozen receipts using docs/benchmark-pilot/build_pilot_results.py.

## Evidence and limits

The slide source and supplied PNG figures are backed by this repository's committed evidence. Full mappings, exact figures and runner prerequisites are in `../../docs/presentations/harbor-materials-demo/EVIDENCE.md`; narrative and research milestones are in `STORY_AND_ROADMAP.md` beside it. `DESIGN_REFERENCE.md` documents how the final presentation's interaction patterns and RSI's JHU palette were used.

The two PNGs are unchanged copies of:

- `docs/chipsff/figures/workflow/chipsff_ge169_workflow_figure.png`, SHA256 `54cff08f9befae8bfc9c3c8062f6adc3be6ad1f46c7ef5392aee2709d1baac23`.
- `docs/mlip-arena/derived-cu2/figures/cu2-mace-curve.png`, SHA256 `e8d1eb9a0b24a47ea9fdb209f5c5fbade2a2eda86281998116ea2f6f764d3e84`.

Four Qwen actor/task cells were run for this pilot: one passed the CHIPS-FF derived task and three received verifier rewards of 0. GPT-6 Luna produced no valid scored trial because its runner hit authentication and workspace-managed policy failures. No human baseline was measured. These derived tasks do not establish source benchmark parity or formal index admission. Agent-assisted review does not replace human scientific, rights, source-author or index-owner decisions. AutoMat's latest phase4 terminal evidence supersedes the older RUNNING snapshot for that execution.

The former yicao-tri [Open-SSI PR #1](https://github.com/Open-SSI/harbor-master/pull/1) was closed after migration because it had no reviews or comments. Its yicao-elina replacement is [Open-SSI PR #2](https://github.com/Open-SSI/harbor-master/pull/2), based on `codex/benchmark-adaptations-pr` at `f518acc`. The stacked pilot PR is [yicao-elina/harbor-master#1](https://github.com/yicao-elina/harbor-master/pull/1). Both replacement PRs were open, mergeable and had no reported checks at the last review.

## Browser verification

Run the local server, then:

```bash
npx playwright install chromium
npm run qa
```

An existing Chromium installation can be selected with `CHROMIUM_PATH=/absolute/path/to/chromium`. To verify the production build, serve `dist` and set `DEMO_URL=http://127.0.0.1:3058/#`.

The QA script checks all 27 pages, local figures, footer-reserve fit, all 24 pipeline combinations, 6 recorded score combinations, 6 athlete pilot cells, tolerance-slider behavior, coverage tabs, agenda links and presenter-route loading. It writes qa/report.json and ignored screenshots. Presentation checks do not validate scientific reproduction or formal human acceptance.

JARVIS MLearn v2 attribution: the Ge-169 reference originates from the [JARVIS MLearn data release, Figshare article 22721047 v2](https://doi.org/10.6084/m9.figshare.22721047.v2), CC BY 4.0. The diagram is the adaptation's retained derived-workflow figure. Its full caption and model/source pins remain in the repository's figure folder. `public/evidence/manifest.json` records every shipped evidence copy and SHA256, including the six verifier outputs and the two solver instructions.

## Language archive and exact JHU reuse

The first Chinese edition is preserved at `../archive/harbor-materials-demo-zh-20261202/`, including its source, static build, notes and planning documents. Its `ARCHIVE_MANIFEST.json` binds the preserved files. The active project is English.

The supplied PDF's editable source is `yicao-elina/RSI-Diagnosis-Tool`, `slides/mof-pfas-mlip-briefing/`, at commit `d3b7ee54e0c6ba85aca91b0081f3e112aa9f36f6`. `JHU_REUSE_MANIFEST.json` records source and destination SHA256 hashes for each reused component and asset. This revision reuses the actual JHU components rather than only borrowing their palette. The earlier custom white navigation and generic harbor cover remain in the Chinese archive.

## English static PDF

`releases/Harbor-Materials-Chemistry-EN.pdf` is the 27-page static companion. It retains the JHU masthead and the default state of each interactive component; use Slidev for the full case explorer. Regenerate with `npx slidev export --output releases/Harbor-Materials-Chemistry-EN.pdf --with-toc`; pass `--executable-path` when selecting an existing Chromium installation. The browser exporter is also available at `/export/` in development mode.
