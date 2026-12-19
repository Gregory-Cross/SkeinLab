# Card 0054: the protected row refutes base multi-04

**Verdict: REFUTED as an edge-exclusion rule.** On the frozen 0045 case 54, shift 0, the original base multi-04 fires on edge `(0,6)`. The unique optimum costs **37** and uses the edge; the cheapest avoiding tour costs **42**. The fit, ranking, and rule decision are certified by rational intervals, not inferred from an approximate replay.

## Frozen case and nearby control

**SOURCE** (0045 REPORT, FREEZE and replay source [1]; locked rule [2]; `CASE.json`, `CERTIFICATE.json`). This is the 55th original of the published `Random(4501)` schedule, in lexicographic edge order, with ten zero potentials. Regenerating the full 45-entry matrix reproduces the frozen bytes (SHA-256 `1c880011baad80bd4c0ea1d5ace37b9dd19a96ee1649eb80d9dd23c01a815e36`). The control is the previous edge index, `(0,5)`, on this same original and shift; exact raw kNN screening already clears it in the 0045 logic since the second threshold cannot be met.

| Context | Degree ordinal − wheel | Raw kNN ordinal − wheel | Hyperbolic min rank ordinal | Fires? | Optimum with / without | Exact label |
|---|---:|---:|---:|---|---|---|
| Target `(0,6)` | 2606 | 1954 | 2978 | **Yes** | **37 / 42** | Required |
| Control `(0,5)` | 2606 | 1210 | 651 | No | 47 / 37 | Excluded |
| Original lock | ≥2503 | ≥1954 | ≥2821 | All three | | |

**SOURCE** (`CERTIFICATE.json`, `independent-dp.log`). All 181,440 anchored unoriented tours were enumerated with integer costs. The certificate includes the two conditional minimizing tours per edge. An independently implemented subset DP with an edge-seen bit re-derived all four optima. The target's minimizing tour is `0,6,9,4,5,8,1,2,3,7,0`; a cheapest avoiding tour is `0,7,3,9,6,5,4,2,1,8,0`. Logs and certificates store twice-cost numerators, but the table uses original cost units.

## What was certified

**SOURCE** (raw features [3], ordinals [2], `CERTIFICATE.json`). Symmetrized 8-NN misses `(1,7),(2,8),(3,5),(4,6)`, so both marked edges see endpoint degree maximum 9 and strict ordinal 2606. The cost-only wheel has hub 8 and cyclic rim `0,7,3,6,9,2,4,5,1` (rotation or reflection gives the same edge set). Both marked edges are absent from the unique least-cost wheel tour (cost 54), hence wheel ordinal zero.

**SOURCE** (hyperbolic fit [3], `CERTIFICATE.json`). The 0045 replay input is in twice-cost units and its positive median is 26. The normalized extent is 19/13. Below are outward-coarsened intervals for squared error before the common relative-stress normalization. The exact rational bounds and all 45 fitted-distance intervals per radius are in the certificate.

| Radius multiplier | Squared error interval |
|---|---|
| 0.35 | [8.513025529911, 8.513025529912] |
| 0.70 | [7.595533776545, 7.595533776546] |
| **1.40** | **[7.351973137345, 7.351973137346]** |

**SOURCE** (`CERTIFICATE.json`). The verifier decided all 720 endpoint comparisons at the winning radius using the literal scaled tolerance `10^-12 × max(1, max fitted distance)`; the smallest guaranteed distance from the comparison boundary exceeds 0.002905466756. Target endpoint shorter counts are **(5,8)**, so its min is 5 out of 8. Of the 45 edge min-counts, **32** are strictly below 5; the original ordinal is `floor(4096×32/44) = 2978`. The control's shorter counts are (1,3). Its min count is 1 and seven edge min-counts are strictly lower, giving 651.

**INFERENCE** (interval argument and code). Every endpoint is a rational on a fixed 10^-54 grid. For cosh on the nonnegative axis, the finite even Taylor sum is a lower bound and the next term divided by one minus an upper bound on subsequent term ratios bounds the positive remainder. Monotone rational bracketing inverts cosh for acosh. Symmetric elimination at both bracket endpoints certifies the number of eigenvalues below each endpoint from pivot signs; two counts differing by one isolate the indexed simple eigenvalue. A verified principal-system solve supplies an anchored eigenvector, then interval normalization and sign-clipped square roots give the two spatial axes. Construct the positive-sheet time coordinates, clamp the Lorentz product at one as in the source, and propagate the interval bounds to stress, fitted distances, and the literal strict rank compares. For the wheel, separate certified angular comparisons are applied to the top-two classical MDS axes. Scaling, changing axis signs, or the auxiliary shear preserves cyclic adjacency up to reversal. The unique minimizing insertion makes the source tie order irrelevant. This certifies the exact-real reading of the fixed algorithm; it is not a general certification of NumPy's floating eigensolver.

**SOURCE** (`pinned-diagnostic.log`). The separately run original NumPy/SciPy emitter diagnostic also matched all 45 hyperbolic ordinals, both marked-edge three-score vectors, and both wheel ordinals. It is a compatibility check, not the proof.

## Disposition and replay

**INFERENCE.** The unresolved required-edge exposure in 0045 is a verified protected firing; the original multi-04 cannot be applied as a safe deletion rule. The other 179 unresolved excluded-edge exposures were not re-evaluated. Neither the control nor this exact replay establishes a population rate or affects the other locks.

**PROPOSED.** Record this exact counterexample in the B2 map and use `CASE.json` as a permanent negative control. Keep machine deletion gated on a genuine certificate rather than a fitted ordinal.

**SOURCE** (run clocks in `replay.log`, `independent-dp.log`, `pinned-diagnostic.log`); from a fresh scratch directory, run the following with the shipped files and historical lock from [2]:

```sh
python -B freeze54.py.txt fresh-case.json
python -B certify54.py.txt fresh-case.json fresh-certificate.json
python -B check54.py.txt fresh-case.json fresh-certificate.json path/to/rules-frozen.json
```

The separate diagnostic needs the pinned modules from [3] as importable files and NumPy/SciPy. See [REFERENCES.md](REFERENCES.md) for the pinned source paths.
