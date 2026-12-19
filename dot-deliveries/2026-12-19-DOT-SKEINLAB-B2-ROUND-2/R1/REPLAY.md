# Replay R1

**SOURCE.** See `INPUT-SOURCES.json`: use `git show <commit>:<path>` from a public SkeinLab scratch clone to materialize each named source under the relative name in its `local` field. Verify each published binding before running; copy this delivery's `postimage/*.py.txt` into `runtime/` as Python modules (remove the final `.txt`). It is safe to replay in a scratch directory with no 0030 or other held-out archive present.

Use the exact published proof objects, with NumPy but no SciPy/proposer imports:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0 \
  python -B runtime/verify_r1.py path/to/R1/logs src
```

**SOURCE.** The replay regenerates original matrices from public inputs and checks their original digest before replaying the cheap screen, exact proof-object verification, complete firing tally, independent optimum labels and optional controls. It recomputes no features and calls no LP optimizer. The author-side proposal replay additionally requires SciPy, an empty output directory, and a file containing the confirmed freeze hash:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0 \
  python -B runtime/replay_r1.py src path/to/empty/logs /path/to/FREEZE_OK
```

**SOURCE.** Author environment: Python, NumPy and SciPy versions in `logs/summary.json`. Solver timing and basis choices can differ by environment; the verifier applies exact arithmetic to the resulting certificate. The output `logs/cases.json` has one instance ledger per selected digest; the original cost vectors are not duplicated there, and replay reconstructs them. The public negative control vectors were already published in 0030. `logs/FIRINGS.csv` has one row per published target firing. A numerical candidate is not proof unless `strict=True` came from `check_t1.verify_lp`.
