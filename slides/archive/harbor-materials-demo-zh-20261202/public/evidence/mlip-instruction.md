# Reproduce one MLIP Arena homonuclear-diatomic curve

This is a **new, bounded workflow-reproduction task** derived from the pinned
MLIP Arena source. It asks for one calculation of the source's homonuclear
diatomics workflow with MACE-MP(M) on Cu2. It does not reproduce the original
model leaderboard, compare model accuracy against DFT, or claim parity with
the upstream benchmark.

## Inputs and fixed calculation

Read `/app/agent_view/curve-spec.json`. It pins the species, distance endpoints,
sample count, cell dimensions, and source workflow paths. For each distance
`r` in `numpy.linspace(r_min_angstrom, r_max_angstrom, npoints)`, construct two
Cu atoms at:

```text
[a/2 - r/2, a/2, a/2]
[a/2 + r/2, a/2, a/2]
```

Use the listed non-periodic cell and no dispersion correction. Evaluate with
`MACECalculator(model_paths="/opt/mlip-arena/model.model", device="cpu",
default_dtype="float32")`. The checkpoint is the SHA256-pinned MACE-MP(M)
release listed in the task context; the image includes ASE, NumPy, SciPy,
PyTorch, and MACE-Torch. The solver runtime has no network access.

For every frame, preserve the input positions, cell, and species and write
`/app/output/CuCu.extxyz` with the model's total energy in eV and Cartesian
forces in eV/Å. Also write `/app/output/metrics.json`, containing the source
analyzer metrics listed below, computed from your output curve:

`force-flip-times`, `force-total-variation`, `force-jump`,
`energy-diff-flip-times`, `energy-grad-norm-max`, `energy-jump`,
`energy-total-variation`, `tortuosity`, `conservation-deviation`,
`spearman-descending-force`, `spearman-ascending-force`,
`spearman-repulsion-energy`, and `spearman-attraction-energy`.

Use the exact conventions from the pinned source analyzer: sort distances in
descending order; shift energy by the value at the largest distance for metric
calculation; project the force on atom 2 along the bond direction; zero radial
forces below 0.01 eV/Å for force-flip counting; zero adjacent energy changes
below 0.001 eV for energy-jump counting; and use the source's Spearman subsets.
Include `name="CuCu"`, `method="MACE-MP(M)"`, and `npoints=618` in
`metrics.json`.

The verifier recomputes the fixed-model curve and source metrics. It accepts
only a complete, finite curve whose per-frame energies and forces match the
recomputed result within 1e-4 eV and 2e-4 eV/Å, respectively, and whose output
geometry and metrics match the declared contract. The verifier reward is a
workflow-reproduction check; it does not measure whether MACE predicts a
physical Cu2 potential accurately.

PyTorch 2.6 changed `torch.load`'s default to weights-only, while the pinned
MACE-Torch 0.3.9/e3nn stack expects legacy loading for the official model and
e3nn constants. The image has a narrow compatibility shim for those two
hash/installation-pinned files only. Do not load any solver-created pickle.
