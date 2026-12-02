# Task mlearn-ge169-mace: MLearn Ge-169 force and stress workflow

Run the CHIPS-FF MLearn analyzer for the supplied 12-atom Ge-169 structure using the pinned MACE-MP-0 medium model. Return the source-format force and stress comparison files and the MAE summary produced by the analyzer.

## Inputs and method

- `mlearn.json.zip` in `/app/data/` contains the one solver-visible Figshare MLearn v2 record `Ge-169`. It includes the DFT reference forces and stress tensor. The structure has 12 Ge atoms.
- The task image contains the pinned CHIPS-FF `MLearnForcesAnalyzer`, `mace-torch==0.3.14`, ASE/JARVIS, and the MIT-licensed MACE-MP-0 medium checkpoint `2023-12-03-mace-128-L1_epoch-199.model`.
- Run the CHIPS-FF analyzer without relaxing or changing the structure, model, data, or calculator settings:

  ```bash
  python /app/workflow/run_mlearn.py
  ```

## Required outputs

Place these files under `/app/artifacts/`:

- `AI-MLFF-forces-mlearn_Ge-test-multimae.csv.zip`
- `AI-MLFF-stresses-mlearn_Ge-test-multimae.csv.zip`
- `mlearn_mace_job_info.json`

Each zipped CSV must contain exactly one row with ID `Ge-169`. The force target and prediction columns contain 36 semicolon-separated components in eV/Å (12 atoms × 3 Cartesian components). The stress columns contain 9 row-major components in GPa (full 3×3 tensor). The analyzer converts the input DFT stresses from kbar to GPa and compares all nine tensor components. The job-info JSON must report `forces_mae_Ge` and `stresses_mae_Ge`, computed as the mean absolute error over the flattened components, in eV/Å and GPa respectively.

The workflow scores only these force/stress outputs. It does not request or score energy, structural relaxation, a population estimate, or a claim about the full CHIPS-FF benchmark. Preserve the analyzer's output values; the verifier applies its published numerical tolerances to this single record.
