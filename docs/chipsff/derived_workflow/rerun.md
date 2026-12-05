# CHIPS-FF derived workflow rerun commands

Commands below assume the repository root as the working directory. The Oracle/no-op receipts in this package are the completed run evidence; rerunning Docker requires the local Colima profile and an available checkpoint download/cache.

## Build and validate the task

```bash
git clone https://github.com/usnistgov/chipsff .work/chipsff-upstream
git -C .work/chipsff-upstream checkout 60a378c4c486138004f5e7a338b8310170c349c6
PYTHONPATH=adapters/chipsff/src python -m chipsff.main \
  --source-dir .work/chipsff-upstream --output-dir .work/chipsff-generated --overwrite
python -m pytest -q tests/test_chipsff_workflow.py
```

## Harbor runtime profile used for the retained receipts

The completed jobs used Harbor 0.26.0, Docker Compose 5.8.1, Docker 29.5.2 `linux/arm64`, and Colima's Docker socket. The local plugin config used for this run lives outside the repository.

```bash
export DOCKER_HOST=unix:///Users/yicao/.colima/automat/docker.sock
export DOCKER_CONFIG=/Users/yicao/Documents/JHU/harbor-master/.work/docker-config
docker compose version
docker info
```

The Oracle and no-op job definitions and exact trial/task checksums are preserved in `evidence/harbor_oracle/` and `evidence/harbor_noop/`. Their receipts identify the original job labels and rewards. In the task checkout, the equivalent Harbor invocation is `harbor run --path tasks/chipsff/mlearn-ge169-mace --agent oracle --n 1` and the no-op control uses `--agent nop`; check `harbor run --help` for syntax changes in later Harbor releases. The recorded run profile had one trial per job.

## Evidence validation and figure reproduction

```bash
uv run python docs/chipsff/validate_evidence.py --source-dir .work/chipsff-upstream
uv run python docs/chipsff/derived_workflow/validate_workflow.py
PLOT_ATLAS_ROOT=/path/to/plot_library \
  python docs/chipsff/figures/workflow/render_workflow_figure.py --panel both
python docs/chipsff/figures/workflow/build_qa_ledger.py
```
