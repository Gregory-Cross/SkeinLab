# 0022 results

**VERDICT: Exact and independently replayed.** GF(2) rank reduction cut candidate work; the extra conditioned bound cut more. Raw descriptor DP was still faster in total on this small set. No new rank theorem.

**SOURCE.** All 16 sparse cases agreed with dense exact Held–Karp in every arm (48 checked certificates), including widths 4–7 with anchors, observed t≤8. Every returned tour was independently repriced. All 12 in-scope 0016 runs returned legal sparse incumbents of the exact optimum price, with no protected-edge exclusion. Its four n=16 cases were NOT RUN by design. In a separate adapter check, 237 forced-edge donor evaluations matched the pinned exact 0016 boxed LP audit. 0016 returns an incumbent and checked edge exclusions, not the same certificate as an exact DP proof.

| Arm | Candidates | Kept | Identical descriptor drops | XOR drops | Strict bound drops | Solve+replay wall (s) |
|---|---:|---:|---:|---:|---:|---:|
| raw | 373,707 | 326,346 | 47,361 | 0 | 0 | 1.3196 |
| rank | 307,940 | 267,693 | 27,293 | 12,954 | 0 | 1.5500 |
| transfer | 289,550 | 251,124 | 24,515 | 11,516 | 2,395 | 1.3976 |

**INFERENCE.** Relative to raw, rank visited 17.6% fewer candidates and was faster on 4/16. The transferred inequality added 2,395 checked strict drops and reduced candidates 6.0% vs rank only, with faster summed solve+replay but faster individual runs in only 7/16. Total time remained above raw. Timings are one controlled author measurement, not a speedup law. Overlap between different prune mechanisms is not additive (rank and identical counts change).

**SOURCE.** Costs include separately measured production and checker replay, with cold row caches and the same 8-second per-arm ceiling; none hit it. Exact reference and the 0016 author pipeline are timed separately. Initial driver diagnostics were preserved (missing CLI argument and baseline serialization/receipt unpacking). The full comparable replay used the frozen algorithms and only corrected outer transport; no chosen-outcome replacements.

| Case | n | Actual width | max t | Optimum | Raw / rank / transfer candidates | Rank / transfer XOR | Bound | CPU-independent wall raw / rank / transfer (ms) | 0016 (s / proofs / gap) |
|---|---:|---:|---:|---:|---|---|---:|---|---|
| grid-8 | 8 | 4 | 4 | 58 | 276 / 276 / 201 | 0 / 0 | 10 | 0.82 / 1.08 / 1.34 | 0.030 / 20 / 0 |
| grid-10 | 10 | 4 | 4 | 90 | 419 / 419 / 368 | 0 / 0 | 13 | 1.38 / 1.52 / 1.53 | 0.069 / 35 / 0 |
| grid-12 | 12 | 6 | 6 | 92 | 1,411 / 1,411 / 1,411 | 0 / 0 | 1 | 4.27 / 5.72 / 6.07 | 0.191 / 54 / 0 |
| grid-16 | 16 | 6 | 6 | 126 | 3,931 / 3,931 / 3,931 | 0 / 0 | 0 | 11.28 / 13.50 / 22.36 | NOT RUN (n>12) |
| ladder-8 | 8 | 5 | 6 | 116 | 989 / 989 / 989 | 0 / 0 | 0 | 6.85 / 3.72 / 3.78 | 0.050 / 20 / 0 |
| ladder-10 | 10 | 5 | 6 | 124 | 1,598 / 1,598 / 1,598 | 0 / 0 | 0 | 7.33 / 5.60 / 6.81 | 0.184 / 35 / 0 |
| ladder-12 | 12 | 5 | 6 | 120 | 2,205 / 2,205 / 2,063 | 0 / 0 | 42 | 10.32 / 8.33 / 9.06 | 0.278 / 54 / 0 |
| ladder-16 | 16 | 5 | 6 | 156 | 3,419 / 3,419 / 3,343 | 0 / 0 | 38 | 13.37 / 12.82 / 14.38 | NOT RUN (n>12) |
| path-8 | 8 | 4 | 4 | 114 | 677 / 677 / 677 | 0 / 0 | 0 | 1.83 / 3.31 / 2.12 | 0.050 / 20 / 0 |
| path-10 | 10 | 5 | 6 | 58 | 8,449 / 7,422 / 7,328 | 170 / 160 | 43 | 22.03 / 26.99 / 25.74 | 0.079 / 35 / 0 |
| path-12 | 12 | 6 | 6 | 74 | 76,056 / 59,013 / 58,946 | 3089 / 3074 | 50 | 270.48 / 309.34 / 309.83 | 0.239 / 52 / 0 |
| path-16 | 16 | 6 | 6 | 90 | 136,808 / 104,744 / 104,632 | 5667 / 5650 | 90 | 529.93 / 572.38 / 569.95 | NOT RUN (n>12) |
| cycle-8 | 8 | 6 | 6 | 65 | 9,043 / 8,342 / 6,132 | 308 / 101 | 427 | 21.54 / 29.62 / 20.76 | 0.032 / 20 / 0 |
| cycle-10 | 10 | 7 | 8 | 64 | 40,270 / 35,202 / 35,156 | 1641 / 1601 | 102 | 113.13 / 176.04 / 133.38 | 0.094 / 35 / 0 |
| cycle-12 | 12 | 6 | 6 | 78 | 18,038 / 16,662 / 16,662 | 345 / 345 | 0 | 53.63 / 89.88 / 74.78 | 0.227 / 54 / 0 |
| cycle-16 | 16 | 7 | 8 | 149 | 70,118 / 61,630 / 46,113 | 1734 / 585 | 1579 | 251.45 / 290.14 / 195.73 | NOT RUN (n>12) |

## Checks and evidence

**SOURCE.** Independent private reviewer reconstructed all 16 input/decomposition hashes and replayed all 48 packaged certificates, per-stage accounting, exact state caps and all 12 0016 incumbents. Seven separately weakened checker conditions were detected by their refusal controls; boundary and checker passed the pinned float-token guard on those modules. Per-bag totals and maximum retained by exposed t are in logs/bag-*.tsv (including closure branch ID); the theorem bounds each exact full degree stratum, not whole bag totals. Strict and XOR witness bundles have an attached archive with a per-case digest ledger.
