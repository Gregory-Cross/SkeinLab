# Development-only replay and table use

**SOURCE.** CPython and dependency versions are in RUN.log. Start in a fresh cloud scratch directory. Copy inert postimages to their names without the trailing .txt. Never install into SkeinLab, run its release machinery, or change its existing exact checkers. No hidden pool input is needed or admitted.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
python -B bootstrap70.py SOURCE_BINDINGS.json legacy
(cd legacy && python -B run25.py dev --jobs 3)
python -B bench70.py test
python -B bench70.py dev-inputs legacy/study/generate25.py cost-input
python -B bench70.py emit cost-input/DEV-COSTS.jsonl.gz new-features --jobs 2
python -B grade70.py cost-input new-features legacy/study/dev grade-out
```

The two generation commands can run independently; launch the evaluator only after both sets of output close. The 1.5 GB legacy feature array is a deterministic replay dependency, not a duplicate file in this branch. Its historical SHA is an identity check, not an assumption of bitwise numeric portability. The portable layer uses lexicographic edges over the exact ordered input identity. Read [TABLE-MANIFEST.json](TABLE-MANIFEST.json) before appending: verify byte size and SHA, row order and IDs, feature and truth units, and exclude rows according to the predeclared cohort. `NEW.npy` has the 33 additional columns; the 1,000 baseline columns have their original order, and the layer appends after them. Do not recompute the candidate universe or transform E/O/R to a feature. The optional private archive holds *development only*: the new feature slab, matching cost and row manifest, exact truth/cheap mask and the evaluation/score tape. Only the same cost-derived groups may be appended; the archive has no external/historical test pools.

**SOURCE.** Reader behavior is fail-closed on immutable row mismatch; verifies every original outcome file against the target mask, independently re-enumerates one eight-city case per family, and rejects residual feature incompleteness without a named LP status. The injected extra-key, noninteger or asymmetric cases cannot enter the emitter. The literal LP micro-control before feature execution checks an unforced two-cluster case with known value 26. A separate development AP replay from the exported raw scores follows in `replay_ap70.py.txt`. Neither replay licenses an exact rule from any additive score.
