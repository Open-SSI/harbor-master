# English edition: reuse of the original JHU Slidev

The supplied reference is **MOF-PFAS-MLIP-briefing-static.pdf**, a 27-page static export titled **MOF Potentials, PFAS and Diagnosis** (SHA256 `2956b8bc5979455d0a9494d097cfb4d51f0cb96575dbcae2ab450d060fb71ffc`). All reference pages were rendered and inspected. Its corresponding editable project is the `slides/mof-pfas-mlip-briefing/` directory in `yicao-elina/RSI-Diagnosis-Tool`, inspected at commit `d3b7ee54e0c6ba85aca91b0081f3e112aa9f36f6`.

The source has subsequent scientific updates; this task borrows its design and reusable components, not its historical scientific claims.

## Actual component reuse

| Original file | Active Harbor file | What is reused | Domain changes |
| --- | --- | --- | --- |
| `components/ProgressTrack.vue` | same | JHU wordmark, 58px Heritage Blue masthead, expandable macro/substep navigation, progress line and pager | Harbor section/page roster; base-relative logo asset URL |
| `layouts/default.vue` | same | Masthead plus absolute frame: top 84px, left/right 48px, bottom 26px; source footnote rail | Harbor imports and `source` frontmatter field |
| `style.css` | `styles/jhu-reference.css` | Exact original JHU palette, typography, layout helpers and cover grammar | Original file unchanged; extensions in separate files |
| `components/CoverLattice.vue` | same | Exact decorative lattice/guest illustration | No scientific dataset is represented |
| `components/TrackTabs.vue` | same | Active role tabs, stable input/task/output flow and four supporting facts | Agent, fixed calculator and control/human-protocol content through `data/actors.ts` |
| `components/StepExplorer.vue` | `components/JhuStepExplorer.vue` | Vertical stage rail, Input/Process/Output panels, parameter table, Result and Boundary | Prop-driven cases for both tasks and actors; controlled state and test IDs |
| `components/RoadmapTrack.vue` | same | Seven interactive milestone nodes, progress line, Work and artifacts / Advance only if panels | Harbor M0–M6 data and accessible test hooks |
| `public/brand/jhu-logo-horizontal-white.png` | same | Exact original JHU wordmark asset | Unchanged |

`slides/harbor-materials-demo/JHU_REUSE_MANIFEST.json` records the source and destination hashes. Imported source files remain editable Vue/CSS. The source project itself was not modified.

## Layout and language

The English deck retains 27 slides and its original scientific figures. All active page text, interactive controls, accessibility labels and presenter notes are English. The JHU masthead appears on every slide, including the cover, matching the supplied example. The earlier custom white chapter rail, generic harbor artwork and Chinese copy are preserved in the archived edition.

The active deck uses the original reference's white canvas, JHU Heritage Blue `#002D72`, Spirit Blue `#68ACE5`, thin blue rules, flat rectangular panels and Helvetica Neue typography. The cover reuses the reference's lattice, composition, title hierarchy and spacing. Its artwork is labeled conceptual.

## Preserved interaction intent

The earlier TRI-AMDD final presentation remains an interaction reference for explanatory case switching, evidence disclosures and progressive explanation. The JHU source now supplies the actual shell and reusable interaction components. CHIPS-FF / MLIP Arena score controls and the proposed coverage explorer keep their scientific content and explicit measurement boundaries.

## Chinese archive

The complete pre-revision edition is preserved at `slides/archive/harbor-materials-demo-zh-20261202/`. `ARCHIVE_MANIFEST.json` records the SHA256 of its source, components, static build, presenter notes, release bundle and planning/evidence files. Installed dependencies and bulk screenshots were excluded. No archived file is edited by the English revision.
