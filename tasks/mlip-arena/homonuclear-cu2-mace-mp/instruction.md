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

## Preserve each frame when writing the curve

Keep the 618 frames in the same order as the `numpy.linspace` input. Do not
sort or reverse the frames in `CuCu.extxyz`; descending-distance sorting is
only for the analyzer calculations below. For every distance, construct an
independent two-Cu `Atoms` object from that exact distance and the cell/PBC in
`curve-spec.json`. Do not wrap, center, round, or otherwise alter its positions
or cell.

Save each calculation's scalar energy and a copy of its `(2, 3)` force array
while that frame is current. Before writing the extended XYZ, store the energy
as the frame's `energy` info value and forces as its `forces` array, then detach
the calculator from that frame. Do not attach the same mutable calculator or
reuse the same mutable `Atoms` object across the saved frames: doing so can
write one frame's final calculator results onto other frames. Write all 618
frames with the `extxyz` format. Read `CuCu.extxyz` back from disk and compute
the metrics from those serialized positions, cells, energies, and forces. This
ensures the reported curve is the curve that the verifier will inspect.

Before writing `metrics.json`, check the re-read file has exactly 618 frames in
input order, each with two Cu atoms, the declared cell and PBC, and a distance
matching its corresponding `numpy.linspace` value. Check every energy and
force is finite. If any check fails, fix the written curve before calculating
metrics.

## Exact source-analyzer metric contract

Implement the pinned `mlip_arena/flows/diatomics.py::analyze` formulas below;
“use the source conventions” alone is not a sufficient specification. Let
`r[i]` be each interatomic distance, `E[i]` the total energy, and
`F[i] = dot((position[1] - position[0]) / r[i], force[1])` the force on atom 2
projected onto the bond direction. First sort all samples by descending `r`,
then define `E0[i] = E[i] - E[0]`, where `E[0]` is the energy at the largest
distance. Compute every metric below on those ordered arrays. Use NumPy and
SciPy conventions (`numpy.gradient`, `numpy.diff`, `numpy.sign`, and
`scipy.stats.spearmanr(...).statistic`) from the pinned runtime.

| JSON field | Exact definition |
|---|---|
| `force-flip-times` | Copy `F`; replace values with absolute magnitude below `0.01` eV/Å by zero; remove zero entries; count adjacent sign changes in the remaining values. |
| `force-total-variation` | `sum(abs(diff(F)))`. |
| `force-jump` | Form `dF = diff(F)`, remove zero entries from `dF` and their signs, find adjacent sign changes in that filtered sequence, and sum `abs(dF[j]) + abs(dF[j+1])` for every sign change. |
| `energy-diff-flip-times` | Form `dE = diff(E0)`; set values with absolute magnitude below `0.001` eV to zero; remove zeros; count adjacent sign changes in the remaining values. |
| `energy-grad-norm-max` | `max(abs(numpy.gradient(E0, r)))`. The `r` array is descending, exactly as in the source analyzer. |
| `energy-jump` | Use the thresholded `dE` values from `energy-diff-flip-times`, remove zeros, then sum `abs(dE[j]) + abs(dE[j+1])` for every adjacent sign change. |
| `energy-total-variation` | `sum(abs(diff(E0)))`, before the 0.001 eV sign-count threshold is applied. |
| `tortuosity` | `energy-total-variation / (abs(E0[0] - min(E0)) + (E0[-1] - min(E0)))`. |
| `conservation-deviation` | `mean(abs(F + numpy.gradient(E0, r)))`. |
| `spearman-descending-force` | Spearman statistic for `r[iminf:]` versus `F[iminf:]`, where `iminf = argmin(F)`. |
| `spearman-ascending-force` | Spearman statistic for `r[:iminf]` versus `F[:iminf]`; the `iminf` sample is excluded. |
| `spearman-repulsion-energy` | Spearman statistic for `r[imine:]` versus `E0[imine:]`, where `imine = argmin(E0)`. |
| `spearman-attraction-energy` | Spearman statistic for `r[:imine]` versus `E0[:imine]`; the `imine` sample is excluded. |

Also include `name="CuCu"`, `method="MACE-MP(M)"`, and integer
`npoints=618` in `metrics.json`. Every numeric field must be a finite JSON
number. Do not emit `NaN` or `Infinity`; the fixed 618-point input has defined,
finite source metrics, and non-finite values indicate an implementation error.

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
