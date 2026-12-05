# Design references and implementation

The requested output is a local Slidev deck. The design combines the interaction patterns from [TRI-AMDD/presentation-design](https://github.com/TRI-AMDD/presentation-design) with the palette and typography of Yi's RSI JHU briefing.

## Inspected sources

- `TRI-AMDD/presentation-design` at `68fefffbc8c7f219c2df8e60f32b9d1ff0ad2dbf`, `slides.md`: the final presentation separates Vision, Steps and News in native speaker notes. The story introduces the scientific question before exposing implementation details and reports evidence with its scope.
- The same repository, `components/AlgorithmBoard.vue`: a fixed six-stage rail, a forward/back/reset replay, switchable strategies, consistent comparison panels and explicit teaching-data disclosure.
- The same repository, `components/StepControls.vue` and `templates/research-story/components/StageStepper.vue`: reusable stateful controls, direct stage selection and concise per-stage explanation.
- `/Users/yicao/Documents/ARC/resourses/RSI-Diagnosis-Tool/slides/mof-pfas-mlip-briefing/style.css`: JHU Heritage Blue `#002D72`, Spirit Blue `#68ACE5`, white backgrounds, Helvetica Neue family, thin blue rules and restrained chart colors.
- The RSI briefing's `components/StepExplorer.vue` and `components/RoadmapTrack.vue`: stage selection keeps input, process and output in stable positions. Roadmap details tie work products to acceptance gates.

## Adaptation

The new deck reimplements these interaction patterns as purpose-specific Vue components rather than copying the final presentation's TRI character assets, campus world or red brand treatment. Its harbor cover is an editable SVG conceptual diagram. It depicts a shared evaluation contract and labels that diagram as a vision, avoiding any implication that all benchmark families already have an identical production runner.

The shell uses a 1280×720 logical canvas. Body margins are 58 px left/right and 58 px top. Body titles are 36 px, section titles 25 px and body text 21 px. Header-free content keeps room for interactive boards, with one consistent footer. The footer carries Yi's owner scope and the slide number.

## Reusable interfaces

- `layouts/default.vue` imports `style.css`, wraps all content in `.harbor-deck` and leaves slide content editable through the default slot.
- `HarborCover` accepts optional `title`, `subtitle` and `eyebrow` strings. A newline in `title` becomes a deliberate line break. Credit and presentation date belong to this owner demo.
- `global-bottom.vue` renders a minimal footer after the cover.
- Shared classes: `.kicker`, `.section-label`, `.lede`, `.two-col`, `.three-col`, `.panel`, `.dark-panel`, `.callout`, `.source`, `.metric`, `.status`, `.big-claim`, `.compact-table`, `.small`, `.muted`, `.accent`, `.mono`, `.spaced`, `.statement`.
- `.status.hold`, `.callout.hold` identify held scientific claims in amber. `.status.proposed` uses a dashed border for proposed work. Verified outcomes retain standard JHU colors.

## Interaction review criteria

1. Stage selection, next, previous and reset must lead to the same deterministic state.
2. Reveals distinguish inputs visible to the athlete from reference information held by the verifier.
3. Teaching simulations, recorded results and proposed interfaces carry distinct labels.
4. A benchmark switch must update the task, expected output and scoring description together.
5. Charts retain metric units and denominators. Raw force, stress and energy metrics do not share a synthetic pooled ranking.
6. A recorded oracle pass is a positive control, not an agent success rate.

The cover and shell introduce no additional scientific measurements and use no external font service or remote graphical dependency.
