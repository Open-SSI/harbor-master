**Figure 2 | One-model Cu₂ homonuclear-diatomic workflow reproduction.** (A)
Total potential energy per two-atom Cu₂ frame from the pinned MACE-MP(M)
checkpoint versus Cu–Cu separation. (B) Radial force on atom 2,
`(r₂ − r₁)/|r₂ − r₁| · F₂`; positive values point atom 2 away from atom 1.
The curve contains 618 deterministic samples from a single model and one
element pair on the source-derived 1.188–7.378 Å grid. No replicate or
uncertainty estimate is available or implied. The sampled energy minimum is
−3.1297 eV at 2.2414 Å; the outward radial force changes sign between 2.2314
and 2.2414 Å. This is a measured model-workflow output, not DFT accuracy,
cross-model ranking, or reproduction of MLIP Arena's full benchmark.

**Provenance.** The source recipe and metric definitions are pinned to
`atomind-ai/mlip-arena@6239aea513c494aeab237fc96ef133b9b1cc204f`,
`homonuclear_diatomic` and `analyze`; the checkpoint SHA256 is
`01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845`.
Measured points come from the Harbor oracle trajectory in `reference-run/`,
not from paper figures or synthetic data. The two panels reuse Plot Atlas's
`timecourse` ordered x–y grammar with markers disabled and no uncertainty band.
