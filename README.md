<h1 align="center">Harbor-Master</h1>

<p align="center">
  <strong>Benchmarks saturate fast, and curating hard ones by hand does not scale.</strong> <strong>Harbor-Master</strong> lets agents do the curating: it takes benchmarks in any format and keeps an open, growing <strong>index</strong> of tasks that are sound, verifiable, and still too hard for frontier agents. People only <strong>sign the verdict</strong>. And it is designed to <strong>improve itself</strong>: learning from every benchmark it adapts and every verdict, so that it adapts the next one better.
</p>

<p align="center">
  <a href="https://harbor-master.org"><img src="https://img.shields.io/badge/🌐_Project_Page-6C63E3?style=for-the-badge&logoColor=white" alt="Project page"></a>
  <a href="https://open-ssi.org"><img src="https://img.shields.io/badge/🔭_Open--SSI-0F766E?style=for-the-badge&logoColor=white" alt="Open-SSI"></a>
</p>

<p align="center">
  <img src="assets/pipeline.svg" width="100%" alt="How a benchmark becomes index tasks. Once per benchmark: fetch, check, adapt, screen, rank and select. Each selected task then goes through a work cell of its own, in parallel: verify, probe, worker, audit (with a fix loop back to verify), difficulty, report, verdict. Accepted tasks land in the index, and every stage writes signed records to the index repository.">
</p>

## Why Harbor-Master

- **Cheapest judge first.** A small decision model takes every gate with a probability; worker and frontier agents step in only when it is unsure. Ranking 70 tasks costs $0.02.
- **Audit before anything runs.** Agents check that each reference solution truly solves its task, and that the instruction states what the tests judge.
- **Repair first, frontier trials last.** Broken tasks are fixed by agents and checked again; frontier agents try a task once, at the end, and stop as soon as the outcome is settled.
- **A signed ledger.** Every decision, trial and verdict is recorded, so nothing runs twice and anyone can check how a task got in.
- **Open.** An index is a git repository: anyone the owner adds curates from their own machine.
- **Self-improving.** Harbor-Master will learn from every benchmark it adapts and from human feedback to upgrade its own harness, so each benchmark it curates makes it better at adapting the next ([Roadmap](#roadmap)).

## Install

You need Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv tool install git+https://github.com/Open-SSI/harbor-master
hm init                          # who you are, and your signing key
```

Try it on a made-up index, with no keys and no Docker:

```bash
hm clone demo-index && cd demo-index
hm curate --demo                 # curate a made-up benchmark, simulated
hm view --demo                   # the dashboard
```

## Contribute to an index

```bash
hm indexes                       # the listed indexes
hm clone INDEX && cd INDEX
hm curate
```

Send the owner the line `hm init` printed, so they can add you. Put your keys in the clone's `secrets.env` (git ignores it): a Claude and an OpenAI key or subscription, an OpenRouter key, and your own `HF_TOKEN`. Before anything is spent, `hm curate` checks each key and model, Docker, and that each agent of the difficulty suite runs a command in a container.

## The curate screen

<p align="center">
  <img src="assets/curate.png" width="100%" alt="The curate screen: the benchmark's stages as boxes joined by arrows with curate lit, four work cells, work cell 1's task at its worker stage, and the log of what each stage found.">
</p>

Type a listed benchmark's name, or paste any link to a new one: an agent finds its repository and release, and you check the draft once. You type in three places; every other box is one `enter`.

| You type | You confirm |
|---|---|
| A **brief**: what matters in the benchmark | A new benchmark's draft, and its checks |
| The **selection**: how many ranked tasks go on | How many work cells run at once |
| A **verdict** on each kept task: `accept`, or `reject <why>` | A benchmark that is rejected, with why |

The line beside curate counts every chosen task as working, waiting, accepted, dropped or left for retry, and the counts add up to the selection. A trial that hangs is stopped, and a box asks whether to retry it or drop the task. A task left for retry (a model that could not be reached, a run you ended) is taken again by the next `hm curate`, and what it already passed is kept. `ctrl+l` leaves (a real run goes on, and `hm curate` shows it again), `ctrl+z` ends the run.

<p align="center">
  <img src="assets/review.png" width="100%" alt="The review box: the report on a kept task, opening with its recommendation and the reasons for it, and an input for accept or reject.">
</p>

## Start your own index

Create an empty GitHub repository, and have a Hugging Face token with write access:

```bash
HF_TOKEN=hf_... hm new my-index --tasks my-lab/my-index-tasks --repo my-lab/my-index
```

`--tasks` is the **task store**, a private Hugging Face dataset for the accepted tasks; `--repo` is where the index's files and records are shared.

| To | Do |
|---|---|
| Set it up | Edit `about.toml`, `protocol.toml` and `skills/` |
| Let someone in | `hm contributors add ...` with the line they sent |
| See where it stands | `hm view` |
| Make the final cut | `hm cut TASK why`; `hm restore TASK` undoes it |
| Get it listed | `hm publish` |

<p align="center">
  <img src="assets/dashboard.png" width="100%" alt="The dashboard: six figures, a curation panel with each benchmark's status, the contributors, and buttons that open the details.">
</p>

## How curation works

A fast **decision** model takes every gate, a **worker** agent builds, audits and repairs, and **frontier** agents are called only when those are unsure or stuck.

1. **Fetch** the benchmark at its pinned release, **check** it as a whole, and **adapt** it to Harbor format if needed.
2. **Screen** each task: an agent executes work, a program grades it, and no model is reported to solve it more than 40% of the time.
3. **Rank** the tasks under your brief and **select** the top ones (at most 24, and a quarter of the benchmark).
4. **Verify and probe**: nothing is run. The worker agent audits whether the reference solution is valid, and whether the instruction gives the form of the answer and the goal the tests check. The decision model decides from each audit. The frontier agent audits again when that decision is unsure or goes against the worker's verdict. A rejection stands only if the last agent to audit found a decisive point itself, and a person confirms every drop.
5. **Worker and audit**: the worker agent tries twice, side by side. A task it solves both times is too easy. When it fails, an audit says whether the task, the agent or the infrastructure was at fault. A broken task is repaired and goes back to step 4, for at most two rounds.
6. **Difficulty**: two frontier agents try three times each, and a task is kept if at most 3 of the 6 pass. A task with no reference solution is kept only if at least one passes, and that trial's work is written as its reference solution, which is audited as in step 4; with no pass it is dropped. The count is checked after every trial, and the run stops once the outcome is settled.
7. **Report**: you accept or reject each kept task. An accepted task goes to the task store as a complete Harbor task.

A benchmark that is rejected, or of which no task is accepted, is dropped after you confirm; anyone may curate it again.

## An index

An index is a git repository; your clone is its folder. Every `hm` command in it pulls first and pushes what is new, and a run claims a whole benchmark, so two people never curate the same one.

| File | Holds |
|---|---|
| `about.toml`, `protocol.toml`, `skills/` | What it is, every setting that can change a result, and what each agent is told |
| `benchmarks.toml`, `contributors.toml` | The benchmarks it may curate, and who may contribute |
| `adapters/` | Code that turns a benchmark into Harbor tasks |
| `ledger/`, `reports/`, `index.toml` | Every signed record, the reports, and the accepted tasks |

## Commands

| Where | Command | Does |
|---|---|---|
| Anywhere | `hm init` | Who you are, and your signing key |
| | `hm indexes`, `hm clone INDEX` | The listed indexes; clone one |
| | `hm new INDEX --tasks ORG/NAME --repo OWNER/NAME` | Start your own |
| In an index | `hm curate` | The curate screen |
| | `hm benchmarks` | The benchmarks and where each stands |
| Owner and leads | `hm view`, `hm cut`, `hm restore` | The dashboard; the final cut |
| Owner | `hm contributors`, `hm publish` | Who may contribute; ask to be listed |

## Roadmap

**Recursive self-improvement.** Every adapter, repair and audit in the ledger ends in a verifiable outcome: a check passes or fails, a decision is upheld or overturned by a person. Harbor-Master will learn from these outcomes and from human feedback to upgrade its own harness (the skills, prompts and scripts its agents use), keeping a change only if it adapts more benchmarks, at lower cost, on benchmarks it has not seen. The more benchmarks it curates, the more it can curate. [RAS](https://github.com/Open-SSI/RAS) does the same for agents running scientific campaigns.

## Development

```bash
git clone https://github.com/Open-SSI/harbor-master && cd harbor-master
uv sync && uv run pytest
uv tool install --editable .     # hm from this checkout
```

[DESIGN.md](DESIGN.md) has the design, the costs, and what is built.

## Scientific benchmark workflow variants (development)

Follow the [benchmark adaptation SOP](docs/benchmark-adaptation-sop.md) for future ports. Pinned-source audits found that [CHIPS-FF](docs/chipsff/REPORT.md) and [MLIP Arena](docs/mlip-arena/REPORT.md) score scientific models, not agent submissions, so each has zero native Harbor agent tasks. Under the explicit request for Harbor workflows, this branch packages one separately named, bounded derived task per source. Neither task claims source or leaderboard parity, full benchmark coverage, production readiness, or curation acceptance. The [CHIPS-FF agent-benchmark design](docs/chipsff/agent-benchmark-design.md) describes how its MLearn pipeline could become a larger, independently verifiable agent workflow; the [Luna panel request](docs/mlip-arena/luna-panel-request.md) asks the target-index owner to consider Luna for formal difficulty evaluation. See the [CHIPS-FF friction log](docs/chipsff/FRICTION_LOG.md), [MLIP Arena friction log](docs/mlip-arena/friction-log.md), and shared [derived workflow guide](src/harbor_master/skills/guides/adapt/derive-scientific-workflow.md).

## Citation

```bibtex
@misc{openssi2026harbormaster,
  title={Harbor-Master: Scalable Multi-Agent Infrastructure for Open, Continual Benchmark Indexes},
  author={The OpenSSI Team},
  year={2026}
}
```
