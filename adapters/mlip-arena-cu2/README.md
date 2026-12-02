# MLIP Arena bounded Cu2 workflow variant

This adapter emits one explicitly derived Harbor task from the pinned
MLIP Arena homonuclear-diatomics workflow. It is **not** a faithful conversion
of an upstream agent benchmark: MLIP Arena scores interatomic-potential models,
not agent submissions. The emitted task asks an agent to reproduce one
MACE-MP(M) Cu2 potential-energy curve, and therefore measures workflow
reproduction under a fixed model rather than model quality or leaderboard
rank. `upstream_parity_established` remains false.

The adapter is standard-library-only and offline. It accepts a local checkout
at the pinned upstream commit, verifies source-file hashes, and emits the
single task `mlip-arena/homonuclear-cu2-mace-mp`. It does not copy model weights;
the task image fetches the official MIT checkpoint at build time and verifies
its SHA256 before the image can be used. Runtime model inference is offline.

```bash
PYTHONPATH=adapters/mlip-arena-cu2/src \
  /Users/yicao/.local/bin/uv run python -m mlip_arena_cu2.main \
  --source-dir /absolute/path/to/mlip-arena-at-6239aea \
  --output-dir /absolute/path/to/generated-tasks
```

The solver-visible task preserves the source curve recipe for one selected
species: ASE covalent/van der Waals radii set the distance endpoints;
`numpy.linspace` sets the sample grid; ASE constructs two non-periodic Cu atoms
in the source's slightly orthorhombic box; MACE-MP(M) returns the energy and
forces. The verifier independently runs that same fixed model calculation,
compares every submitted energy/force to the generated reference with declared
tolerances, and checks the curve metrics implemented by the source analyzer.

The model-load compatibility shim is limited to the exact MACE checkpoint and
the installed e3nn `constants.pt`. Those two trusted, pinned files are loaded
with PyTorch's legacy pickle mode because the source registry's MACE-Torch
0.3.9 calls `torch.load` without a `weights_only` argument, while PyTorch 2.6
changed that default. No solver-submitted file is loaded through this shim.

The task is an engineering and workflow-reproduction diagnostic only. The
upstream leaderboard aggregates multiple metrics over many elements and model
families; this one-element, one-model check cannot reproduce those ranks, the
paper's full benchmark, or model-to-DFT accuracy. Do not use its reward as a
scientific-quality claim or benchmark-parity result.
