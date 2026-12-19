# Independent finite replay of 0035

**SOURCE / checked:** On the first 10 labelled draws in each of 0035's three frozen random cohorts, all 323 independently identified X2 candidates had exact `LP_e > OPT` (72, 119, 132 respectively; minimum margin 1 in every sample). This reconstructs historical draws, exact tour labels and LP values; it does not compare against the private negative-row certificate tape. No new population was searched.

**SOURCE / checked:** We verified the original rational witness in each of the 38 public random X3-only separation rows, as well as both adaptive hits and the fixed prism. An independently formulated LP and second method returned each same value. Of the 38 random rows, 35 have `LP_e = OPT`, three have `LP_e < OPT`; all 38 have a costlier best forced tour, and at least one 2-local tour through the forced edge. The per-cohort counts and run clocks are in the log. Method and bounds apply only to these fixed n ≤ 8 historical cases.

**SOURCE / inputs:** [0035 pinned delivery](https://github.com/Gregory-Cross/SkeinLab/tree/c831e9cfad31bf0313c1021ad55085efbece349d/dot-deliveries/2026-12-19-DOT-SKEINLAB-TWO-OPT-VS-DUAL) `FREEZE.md`, `EVIDENCE.json`, `OUTPUT_BINDINGS.json`, `postimage/lp35.py.txt`, and `logs/{n7,n8a,n8b,hill,prism}-hits.jsonl`. `EVIDENCE.json` SHA-256 `20a8d1e5596bf5fe4626c54a0ee6bfceb1380a23bb9ec141bd99624e99c74a2b` matches the 0035 output seal. Each of the five hit files matches its exact archive member digest in `EVIDENCE.json`; only those public copies were used. Historical random draw IDs and costs in the examined X3 hit rows were independently bound to the original RNG streams.

**INFERENCE / independent method:** Enumerate undirected tours and for each fixed cost class test moves against only *strictly* cheaper masks. This allows exchanges that retain the forced edge and faithfully treats ties. In the second LP formulation, drop the forced coordinate (substitute its fixed contribution in degrees and right-hand sides) and encode every nontrivial shore avoiding the last city via `x(E(S)) ≤ |S|−1`; degree equations imply equivalence to cut inequalities. Unlike 0035's HiGHS dual simplex, the second method uses HiGHS-IPM. Its floats only propose exact rational vectors. Recompute the original LP-box, degrees and all-shore constraints directly on the recovered primal. For upper cut rows `Cx≤H` and degree rows `Ax=B`, use exact multipliers `q≤0` and unrestricted `p`. The lower bound is `c[e]+Bp+Hq+sum_j min(0,c[j]−(Aᵀp)_j−(Cᵀq)_j)` on the remaining box; require exact equality to the primal objective. The stored original hit proof is checked separately in its stated cut-sign convention. A failed status or reconstruction never supplies an answer.

**SOURCE / replay command:** Materialize `independent38.py` in scratch and obtain the five pinned 0035 original raw hit files and `EVIDENCE.json` under suitable paths. The JSONL destination must not exist. Use Python 3.12.16 and SciPy 1.17.0 or report a changed environment.
```sh
ulimit -v 1048576
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -u independent38.py \
  --freeze 2f4dbb54a3c11e07ba3cf9b0a575f6b3e6b116b1 \
  --public-files path/to/pinned/0035/logs --evidence path/to/pinned/0035/EVIDENCE.json \
  --output checks38.jsonl
```
