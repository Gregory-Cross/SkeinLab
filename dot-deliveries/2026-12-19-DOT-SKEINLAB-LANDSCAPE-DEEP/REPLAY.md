# SOURCE · Replay boundary

The branch contains text-only author postimages. Materialize them into a scratch `src/` without the terminal `.txt` suffix, except `gen21.py.txt`, whose exact pinned bytes are run only through a five-function AST selection. Copy no files to an installed SkeinLab checkout. Numerical grading and fitting may use NumPy; nothing installs an exact project module. No B2 holdout input is needed or accepted. The source-admission roster's `i` is a within-generator index, not a global sequence ordinal; the sequential tape ordinal is the row position verified using the roster and per-instance edge span.

Use the named 0070/0071 development-only immutable files from SOURCE_BINDINGS.json, plus a new output directory per stage. The shell sequence below assumes `D70` is the verified 0070 replay directory and `D71` is the verified 0071 run directory (not a live repository); it is schematic but runnable after setting those two local environment values.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
CASES="$D71/cost-only/CASES.json"
COST="$D71/cost-only/COSTS.jsonl.gz"
OLDLAND="$D71/feature71-validated/NEW71.npy"
mkdir -p build first second scores facts
c++ -O3 -std=c++17 src/kernel74.cc -o build/kernel74
c++ -O3 -std=c++17 src/opt74.cc -o build/opt74
python -B src/emit74.py "$COST" "$CASES" first build/kernel74 src/gen21.py.txt "$OLDLAND"
python -B src/emit74.py "$COST" "$CASES" second build/kernel74 src/gen21.py.txt "$OLDLAND"
cmp first/FEATURE-SEALS.json second/FEATURE-SEALS.json
python -B src/audit74.py "$CASES" "$COST" first facts/INDEPENDENT.json
python -B src/grade74.py "$D70" first "$CASES" "$COST" scores
build/opt74 scores/COMPARE-COSTS.txt >facts/EXACT-OPT.txt
python -B src/diagnostic74.py "$CASES" scores first "$D70/grade/TRUTH.npy" facts/EXACT-OPT.txt facts/DIAGNOSTICS.json
python -B src/rules74.py "$CASES" "$COST" "$D70/grade/FOLDS.json" "$D70/grade/TRUTH.npy" first scores facts
```

The two cost passes seal the exact tape, slabs, schema and best endpoints. Compare their hashes and the supplied digests before appraising scoring. In this run the first cost pass was sealed before any grade, and the repeat overlapped independent checks; the score-only exact cost reference ran after the fitted scores existed and the repeat matched. Roundoff in scores may vary by BLAS build; compare the independent AP, archive model and score arrays, signed contrasts and decisions. Timings are observational and need not replay bitwise.

Archive contents: TAPE.txt (fixed chronological arm/start metadata and original-coordinate start/end tours); separate cost-only `FEATURES74.npy`, `ATOMS74.npy` and row key bind; `SCORES.npz` (row IDs, arm names, every true/shuffled label and every development comparison score); `MODELS.npz` plus `MODEL-BINDS.json` (all frozen model coefficients and train transformations); `COMPARE-GROUPS.json` (case/row partition); strict certificates and exact comparison-only objective values; `WORK.csv` and `EXTRACT.csv` for proposal versus extraction work. `ATOMS74.npy` contains integers; its rule columns' denominators and abstentions are documented in SCHEMA74.json. The archive intentionally does not duplicate pinned upstream arrays. Runtime audit compares exact-matrix costs and rank scores without interpreting the statistical model as a checker.
