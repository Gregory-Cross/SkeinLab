# Replay T2

**SOURCE.** Reproduce card 0030 T0 first (the same exact labels, corpus and case order). Use its published development inputs and cost-only tiny/random features, never a prior held-out bundle. Reproduce T5A and T5B if running the expanded arm; use card 0030's independently supplied emitters, declared metadata, and tables. Public per-case numerical/statistical claims are independently summable from the accompanying CSV and per-rule JSON ledgers. Large X tapes remain in the T0/T5 owner-private or reproducible artifacts, not in this public folder.

**SOURCE.** Working run commands, after staging the named T0 and T5 inputs in scratch. Copy `postimage/*.py.txt` to Python modules, and use the pinned T0 layout for legacy libs and label oracle. `COLUMN-BLOCKS.tsv` is from the pinned 0027 development layout. `REMOTE_FREEZE` contains the verified card 0030 freeze commit in the bench directory's parent. Each arm's rule JSON was hashed before any tiny/random case evaluation.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
python -B test30.py
T=/path/to/card0030/bench
P=/path/to/card0030/work/T0/base
C=/path/to/card0030/work/T2/input/column-blocks.tsv
python -B context_audit30.py "$T"
A=/path/to/card0030/work/T5A
B=/path/to/card0030/work/T5B
for opt in base expanded; do
    extra=()
    if test "$opt" = expanded; then
      extra=(--extra "$A/emitter.py" "$A/feature_metadata.json" "$A/private/dev_features.npy"
             --extra "$B/emit5b.py" "$B/logs/features5b-metadata.json" "$B/logs/features5b.npy")
    fi
    prefix=(--bench "$T" --pinned-base "$P" --column-blocks "$C" --out "logs/$opt")
    python -B rules30.py search "${prefix[@]}" "${extra[@]}"
    (cd "logs/$opt"; sha256sum rules-frozen.json > RULES-LOCK.sha256; sha256sum -c RULES-LOCK.sha256)
    python -B rules30.py falsify "${prefix[@]}" "${extra[@]}"
    python -B reconcile30.py --out "logs/$opt" --bench "$T" --pinned-base "$P" --t1 /path/to/card0030/work/T1
done
python -B summarize30.py --here . --bench "$T"
```

**SOURCE.** Expected format: explicit canonical T0 local edge order, no pickle, full-development rows aligned to input IDs and immutable offsets. False triggers are re-enumerated via the separate permutation oracle at n<=8, and benign vacuous or missing branches are not survivors. Timings may vary; rule content, corpus IDs, exact labels and fixed-set counts should not vary if pinned numerical library outputs match. Finite probe outputs are logged to make material floating-environment changes visible.

**SOURCE.** The public delivery's per-rule trial CSVs use the reversible `CASE-IDS.csv` index and the public firing CSV retains every hard-E/protected trigger rather than the irrelevant easy-E rows. `compact_logs30.py` applies the same lossless index formatting to trial rows. These publication-only transforms did not change the locked rule JSON. Public count replay uses no private archive. The private full firing CSV archive was Zip-replayed and can also recover easy-E hits, which are never used as new coverage.
