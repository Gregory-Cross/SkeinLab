# Reproduce Card 0073 in fresh scratch

**SOURCE.** Postimages are intentionally inert `.py.txt` files. Restore their names in a new scratch directory; do not install them into SkeinLab. The experiment was run with CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. See [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) for the three tiny historical modules (`star68.py`, `check68.py`, `kinds70.py`) to read at the pinned revisions. Verify the named blobs and SHA-256 of the bytes before use. No private prerequisite or held-out checkout is needed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
mkdir out
python -B make73.py out
(cd out && sha256sum -c PANEL.sha256)
python -B ladder73.py out out/LADDER.json
python -B features73.py out/CASES.json out/PANEL.sha256 out
python -B grade73.py out
python -B audit73.py out
python -B controls73.py out/CONTROL-0038.json
python -B table73.py out out
```

**INFERENCE.** The matrix digest should match the public freeze. Feature measurements and model scores reproduced byte-for-byte on this runtime, and all non-timing proof tape and metrics fields matched. Time fields and tape hashes containing them will naturally change between runs. The panel file binds exact labels and the common cheap screen; no loom or SkeinLab state is written. Fit execution can run after freezing CASES/PANEL in a separate process: it reads only the cost input, a seal and its pinned dependencies. Full LP verification and integer replay do not call a floating optimizer in the audit phase. A refusal is not upgraded to an exclusion.

**SOURCE.** The standalone private exact-tape ZIP has its SHA-256, size and member digests in [TAPE-MANIFEST.json](TAPE-MANIFEST.json). It holds the original sealed panel, exact per-edge proof tape, exact chooser prediction outputs, cost-only feature slab and runtimes. Public cost matrices and code suffice to reconstruct without that ZIP. The right columns of RUNG-TAGS.tsv are exact proof-reason codes from REASON-COUNTS.json; `proof_mask` is in JV/MAX3/TREE/SEC/COMB/X2/X3/PROP order. Eight-city indices use lexicographic `combinations(range(8),2)`; the exchange tour IDs are anchored at zero and keep only second-city < last-city orientation. The public CONTROL-0038.json is supplementary and stays outside the 60-graph panel.
