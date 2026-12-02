# CHIPS-FF Harbor workflow variant

This adapter builds one derived Harbor workflow task for the pinned CHIPS-FF MLearn/MACE path. CHIPS-FF itself is a scientific model-evaluation suite and has no native source-scored agent tasks. The generated task therefore does **not** claim benchmark parity, paper-scale coverage, or curation eligibility.

The task runs the pinned `MLearnForcesAnalyzer` on the single CC-BY-4.0 record `Ge-169` with the released MACE-MP-0 medium checkpoint, then checks the source force and full-tensor stress outputs and MAEs. The only source-code change accepts the current MLearn v2 3×3 kbar stress representation alongside the source's older six-component representation.

Run the standard-library adapter with:

```bash
PYTHONPATH=adapters/chipsff/src python -m chipsff.main \
  --source-dir /absolute/path/to/chipsff-at-60a378c4 \
  --output-dir build/chipsff-tasks --overwrite
```

The source tree must be a clean checkout at commit `60a378c4c486138004f5e7a338b8310170c349c6`. The generated task is a deterministic one-record workflow variant; `adaptation.json` carries the changed estimand and rights/provenance notes.
