# R3 · Boundary scan beyond the original family

**PASS (development only).** At the frozen cuts, strict same-complement dominance certified **319 of 388 unique screen-open true exclusions** and **229 of 298 unique true exclusions still open after T3 with R0**. The 229 were spread over 41 cases and all 15 sampled families. Width 3 alone certified **180 of 280** after T3. No optional or required edge was excluded. This is evidence from small screened instances, not a general pruning rate or timing result.

## Frozen experiment and checks

- **SOURCE:** The 0033 `FREEZE.md` at `5f992bdecb3ce72f5ad0e776e745a68b0d308699` fixes `n=8,10,12`, each of 15 generator families, original draw indices `0,1,2`, exact widths `2,3,4` and 18 owned edges per side. No draws were replaced. All 135 generated integer matrices matched their pinned T0 census IDs and offsets. No 0025 test or held-out input was used.
- **SOURCE:** Original T0 archive manifest hashes matched all 135 regenerated 0025 cheap-screen receipts, including the incumbent, exact mask and original label record. The numerical proposer ran with zero forced requests; the original independent checker validated strict LP/1-tree exclusions in exact arithmetic. Screening and cut selection did not use optimum labels. Widths used the best vertex balance, then lexicographic boundary and left exterior, with the smallest exterior vertex on the left and all boundary-only edges owned by the left piece. A separate exhaustive cut-order checker matched all 405 dispositions or selected cuts.
- **SOURCE:** On each eligible cut, the old T4 proposer and independent path-state checker agreed. Exact 0025 DP labels and optimum counts were then regenerated with the pinned scorer and matched the pinned census; all 45 at `n=8` also agreed with anchored brute-force enumeration. The residual optimum equalled the original optimum on all 361 completed joins. No protected edge was excluded by the screen, T3, or any join. On the scored cut-edge rows, all 801 optional and all 3,211 required occurrences were classified correctly. Across the entire 135-case cohort, the checked cheap screen removed 4,139 edges; checked T3 added 91 exclusions and marked 842 edges forced (all required). The 14 pinned T3/T4 control tests passed.

## Result by width

A denominator counts **true excluded edges** in the support at eligible cuts. Overall rows use unique (instance ID, edge) pairs. Screen-open support determines each cut; the T3 column is a verified subtraction from closures on that same support, not a second selection of cuts after propagation.

| Exact width | Eligible cuts / 135 | Same state / screen | Pointwise / screen | Same state / after T3 | Pointwise / after T3 | Full fixed-piece reference, after T3 |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 109 | 249/249 | 249/249 | 169/169 | 169/169 | 169/169 |
| 3 | 124 | 187/368 | 268/368 | 123/280 | 180/280 | 280/280 |
| 4 | 128 | 121/388 | 255/388 | 76/298 | 165/298 | 298/298 |
| Union | 361 cuts, 128 cases | 300/388 | 319/388 | 212/298 | 229/298 | 298/298 |

**SOURCE:** `logs/SUMMARY.json`, width-specific cut and family-size logs. Of 405 scheduled cuts, 44 were ineligible: 12 over the combined 36-edge cap, 17 with a separator but no split within both side caps, and 15 with no separator. Respectively for `k=2,3,4`, those triples were `(4,9,13)`, `(4,6,1)`, and `(4,2,1)`. Of 514 after-T3 pointwise width occurrences, 285 repeat an instance-edge pair; the union is 229. Widths 2, 3 and 4 alone contributed 37, 12 and 6 unique after-T3 closures not made by either other width. For width 3, 39 of its 180 after-T3 closures had no feasible tour containing the edge in its screened support; 141 had a feasible using-edge join and still passed the strict test.

| Family | Eligible width rows / 27 | Pointwise / screen | Pointwise / after T3 |
|---|---:|---:|---:|
| Circle | 27 | 18/18 | 16/16 |
| Clustered | 25 | 45/51 | 33/39 |
| Drill | 18 | 22/22 | 6/6 |
| Gaussian | 27 | 22/22 | 16/16 |
| Grid | 27 | 9/9 | 6/6 |
| Kalmanson | 27 | 15/15 | 12/12 |
| Metric | 21 | 32/39 | 25/32 |
| Nonmetric | 27 | 11/11 | 6/6 |
| Obstacle | 27 | 15/15 | 5/5 |
| Road | 20 | 11/37 | 9/35 |
| Sphere | 27 | 5/5 | 3/3 |
| Supnick | 24 | 94/108 | 76/90 |
| Tie-rich | 11 | 3/17 | 2/16 |
| Torus | 26 | 6/8 | 5/7 |
| Uniform | 27 | 11/11 | 9/9 |

| Size | Eligible width rows / 135 | Pointwise / screen | Pointwise / after T3 |
|---:|---:|---:|---:|
| 8 | 128 | 52/56 | 27/31 |
| 10 | 120 | 127/136 | 92/101 |
| 12 | 113 | 140/196 | 110/166 |

**INFERENCE:** Scope matters. Counting even true exclusions on cases that never had an eligible cut, the same 229 after-T3 proofs cover **229/363**, not 229/298. Widening the separator creates more opportunities but not necessarily more same-complement replacements on the selected cuts; success sets are not nested by width. The widest arm is not automatically the best first try. Review the width-3-only cases and the road/tie-rich misses before proposing wider or alternative splits. These are nine predetermined draws per family, with some highly structured early draws, not a population estimate or evidence of transfer to new complements.

## Required clarifications on 0030

**SOURCE (R0):** 0030 already implemented saturation in T3 `postimage/ripple30.py.txt` within `propagate`: `len(fixed) == 2` excludes every other live incident edge. The independent `ripplecheck30.py.txt` checks both the inference and saturation at termination. R3 reused those same routines, seeded only by the checked screen. The 91 is a new cohort count, not a replacement for the published 4,914.

**SOURCE (quantifier):** 0030 T4 `postimage/author/join30_check.py.txt` lines 192–198 implements the correct fixed-complement form. For each realized far-side descriptor `tau` with a compatible edge-using local forest it requires some compatible avoiding local forest `sigma'` for the same `tau`, with a strictly smaller joined sum. Compare `min_avoiding(tau)+b(tau) < min_using(tau)+b(tau)`; the checked code cancels the identical `b(tau)`. This uses complete finite local minima and applies to any concrete far forest of that descriptor; it does not swap the far forest to get a better bound. Ties fail. Where no using-edge join exists, a feasible avoiding tour is still required. The same-state rule separately requires a strict improvement for each identical near state, and the global join reference may change the far state. There was no quantifier change warranting a 0030 rescore.

**SOURCE (F1):** 0030 clarification commit `3562bf7903782fee55851bfe003236f734010afc` was committed at **09:42:14Z**. T4's recorded window was **09:40:51Z–09:44:43Z**; the commit was **83 seconds after the run start**, not demonstrably locked before that run. The review independently replayed 0030's evidence; that does not change chronology. R3 began after the 0033 freeze was committed and verified.

## Replay

All prior code is at SkeinLab commit `28dab15174caa3fd73d207a4192d1d9b1e5a2f46`. Stage the new postimages and the following old postimages as `.py` in scratch:

- `dot-deliveries/2026-12-19-DOT-SKEINLAB-FULL-CATALOGUE/postimage/author/`: `study/generate25.py.txt`, `study/labels25.py.txt`, `whole25.py.txt` (flatten into scratch).
- `dot-deliveries/2026-12-19-DOT-SKEINLAB-FITS-AT-SCALE/author/`: `bounds18.py.txt`, `bounds18_check.py.txt`.
- `dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T3/postimage/`: `ripple30.py.txt`, `ripplecheck30.py.txt`, `test_ripple30.py.txt`, `boundfixture30.py.txt`, `fixturecheck30.py.txt`.
- `dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T4/postimage/author/`: `join30.py.txt`, `join30_check.py.txt`, `test_join30.py.txt`.
- T0's `logs/DEV-CENSUS-*.csv` to `census/`; `logs/ARCHIVE-MEMBERS-*.jsonl` and `logs/ARCHIVE-MEMBERS-SEAL.json` to `manifest/`.

Use Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 for the run as performed. Do not credit regenerated screens as historically identical if the sealed original receipts fail comparison.

```sh
mkdir -p replay
python -B -m unittest -v test_join30 test_ripple30
python -B r3_scan.py propose census CAPSULES.jsonl
python -B r3_check_cuts.py CAPSULES.jsonl
python -B r3_scan.py score census CAPSULES.jsonl --out replay --manifest manifest
```

The public summary groups and width-sharded transcripts are derived from those outputs. `logs/PRIVATE-BINDINGS.json` seals the private `0033-R3-REPLAY.zip` containing the pre-score proof capsules and scored edge ledger; recompute every count without it by running the commands above. Recorded proposal runtimes inside capsule proofs are not deterministic, are not checked as mathematical evidence and are not compared here.
