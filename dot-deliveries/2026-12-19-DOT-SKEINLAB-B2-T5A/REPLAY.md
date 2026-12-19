# T5A replay

**SOURCE.** Use T0's READY development bundle only. Reconstruct the T0 bench from its public generator and pinned 0025 development digest. The T5A postimages are .txt to preserve SkeinLab's guards; copy them to the corresponding .py names in isolated scratch. Do not run the old benchmark entry point in a mode that opens held-out material.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest -v test_emitter test_stats
python -B run.py emit --bench PATH/TO/T0/dev --out T5A --freeze FROZEN_PUBLIC_SHA --jobs 2
python -B run.py score --bench PATH/TO/T0/dev --out T5A --freeze FROZEN_PUBLIC_SHA
python -B summarize.py T5A --schema PATH/TO/0025/SCHEMA.json
python -B archive.py T5A T5A-public
```

**SOURCE.** Replay the headline tables directly from public evidence, without the ZIP: run summarize.py with the published T5A folder and the pinned 0025 SCHEMA.json. It reads EMIT-CASES and AP-TOTALS shards in numeric order with the repeated header skipped on each shard. CORRELATION-BLOCK-MAX gives the ten exact legacy-column-range maxima per new feature (including the full scored-row count), which are sufficient to reproduce closest old feature and all novelty-bar outcomes. LP-AUDIT-TOTALS gives the aggregate leakage diagnostic. A reader can regenerate the per-pair correlation and per-case LP audit from the private score tape or the above public code. Archive member digests are in logs/PRIVATE-ARCHIVE-BINDING.json and inside the private ZIP.

**SOURCE.** Time and solver-incidence availability are observational on the stated platform. Replaying numerical features requires the logged NumPy/SciPy versions and one BLAS thread per worker; ambiguous LP cases, numerical refusals and wall limits are not replaced by label-based fallbacks. Changing machine speed can shift wall-cap statuses; a budgeted replay should report such differences rather than silently substituting values.
