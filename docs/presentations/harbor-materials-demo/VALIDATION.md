# English JHU edition and athlete-pilot validation

2026-12-02, America/Los_Angeles. The English JHU edition now includes measured athlete-pilot evidence. The Qwen trials ran through the derived Harbor task contracts; the Luna setup remained infrastructure-blocked.

## Archive integrity

The pre-revision Chinese edition was copied before edits to `slides/archive/harbor-materials-demo-zh-20261202/`. Its `ARCHIVE_MANIFEST.json` binds 115 source/build/evidence/planning files. Every archived hash was checked after the English revision and remained unchanged. Installed dependencies and bulk screenshots were excluded from the snapshot.

## Original JHU reference

All 27 pages of the supplied MOF/PFAS PDF were rendered and inspected. Its local editable Slidev project was located. The active deck reuses the actual ProgressTrack, CoverLattice, TrackTabs, StepExplorer and RoadmapTrack components, original stylesheet and original JHU wordmark. `JHU_REUSE_MANIFEST.json` records source/destination hashes and whether copies are byte-identical. The original source project was not edited.

## English and browser checks

- All 27 active slides, presenter notes, component text and accessibility labels scanned without Chinese characters.
- Production Slidev build passed with relative assets and hash routing.
- Final browser report: `slides/harbor-materials-demo/qa/report.json`, 27 slides, zero failures.
- Original JHU logo masthead rendered on every page; page text and scientific images loaded.
- Three reused TrackTabs actor views, seven reused RoadmapTrack gates, both before/after cases, all 24 workflow states, six control-score states, six athlete-pilot cells, inclusive tolerance simulation, four proposed coverage axes, agenda navigation and presenter route passed.
- Workflow checks include bounds and panel/rail separation from controls. Long artifact filenames and English labels were visually checked after spacing fixes.
- A bounded follow-up check (`qa/unit-glyph-check.json`) verified Angstrom units in the four affected built workflow states after replacing ambiguous ASCII A labels with Å.
- Earlier scientific claim boundaries and source figures remain unchanged. The independent evidence review is retained in EVIDENCE.md.

## Static PDF

`releases/Harbor-Materials-Chemistry-EN.pdf` contains 27 pages at 960 × 540 pt, matching the supplied reference aspect and export dimensions. The final export was rasterized; the updated athlete and roadmap pages were inspected at presentation size. The PDF preserves each interactive component's default state. Slidev retains the complete interaction.

## Delivery scope

The active static web archive has been rebuilt as the English JHU edition. The Chinese build and earlier web archive remain inside the immutable snapshot. Four Qwen trials ran in local Harbor task containers: one passed and three were rejected. GPT-6 Luna produced no valid task response because the runner hit authentication and workspace-managed policy blocks. No human baseline or Slurm job was run, and no external deployment was created. The roadmap and generalization studies remain proposals. Presentation checks do not replace human scientific or owner acceptance.
