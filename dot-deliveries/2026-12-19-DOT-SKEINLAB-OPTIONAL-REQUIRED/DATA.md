# Dataset and exact labels

**SOURCE.** 768 nominal draws per panel. All matrices are symmetric positive integer off-diagonal, n=8…16, and use no optical or external data source. The n-dependent schedule and lower-median binary guard are frozen in FREEZE.md. Sources: gen21.py, label21.py and feature21.py in postimage; their pinned dependencies were recorded in MODEL-LOCK.json. All repeated conservative fingerprints were refused across the four panels without regeneration.

**INFERENCE.** An optimum extends only minimum-cost rooted prefixes in the subset DP. Keep every exact argmin predecessor. Forward multiplicity times reverse completion multiplicity counts uses of an internal DAG arc; root start/close arcs also count. Rotation is fixed at vertex 0 and reversal pairs tours, so divide counts and edge frequencies by exactly two. Zero, some, or all yields E/O/R. The aggregate verifies divisibility, sum(edge_counts)=n×optimum tours, and exact repricing of a Hamilton permutation. Independently check small fixed controls by exhaustive permutations. Training/evaluation matrices are prepared from original costs before label computation; witness counts never enter scoring.

| Panel | Admitted | Duplicate rejects | Exact-labelled/unknown edges | Tied graphs | Literal-V1 graphs |
|---|---:|---:|---|---:|---:|
| dev | 742 | 26 | 32,450 / 0 | 630 | 233 |
| id | 715 | 53 | 31,590 / 0 | 611 | 206 |
| spokes | 707 | 61 | 31,217 / 0 | 479 | 198 |
| new | 680 | 88 | 30,352 / 0 | 680 | 171 |

## By held-out family × n

Median time per admitted case; the label timer includes prescribed small exhaustive spot checks.

| Pool | Family | n | Count | Duplicate | E/O/R | Tied graphs | Literal V1 | Median label s | Median features s |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| id | clustered | 8 | 31 | 8 | 425 / 310 / 133 | 26 | 5 | 0.00043 | 0.05562 |
| id | clustered | 9 | 38 | 1 | 696 / 518 / 154 | 33 | 12 | 0.00094 | 0.06237 |
| id | clustered | 10 | 35 | 3 | 829 / 593 / 153 | 33 | 10 | 0.00243 | 0.07325 |
| id | clustered | 11 | 19 | 0 | 537 / 442 / 66 | 19 | 7 | 0.00572 | 0.07305 |
| id | clustered | 12 | 13 | 0 | 508 / 283 / 67 | 12 | 4 | 0.01406 | 0.07533 |
| id | clustered | 13 | 3 | 0 | 124 / 103 / 7 | 3 | 1 | 0.03578 | 0.12350 |
| id | clustered | 14 | 2 | 0 | 60 / 121 / 1 | 2 | 1 | 0.08035 | 0.13583 |
| id | clustered | 16 | 1 | 0 | 32 / 88 / 0 | 1 | 1 | 0.76981 | 0.08694 |
| id | drill | 8 | 32 | 6 | 340 / 453 / 103 | 30 | 6 | 0.00043 | 0.05641 |
| id | drill | 9 | 34 | 5 | 424 / 724 / 76 | 34 | 8 | 0.00092 | 0.06456 |
| id | drill | 10 | 38 | 1 | 683 / 931 / 96 | 37 | 12 | 0.00250 | 0.06622 |
| id | drill | 11 | 19 | 0 | 486 / 512 / 47 | 19 | 6 | 0.00592 | 0.07602 |
| id | drill | 12 | 13 | 0 | 360 / 480 / 18 | 13 | 5 | 0.01364 | 0.07657 |
| id | drill | 13 | 3 | 0 | 114 / 118 / 2 | 3 | 1 | 0.02448 | 0.07931 |
| id | drill | 14 | 2 | 0 | 71 / 110 / 1 | 2 | 1 | 0.07994 | 0.07718 |
| id | drill | 15 | 1 | 0 | 39 / 66 / 0 | 1 | 1 | 0.24637 | 0.09269 |
| id | road | 8 | 33 | 5 | 468 / 316 / 140 | 28 | 8 | 0.00038 | 0.05234 |
| id | road | 9 | 35 | 3 | 686 / 409 / 165 | 29 | 9 | 0.00096 | 0.06533 |
| id | road | 10 | 37 | 2 | 900 / 582 / 183 | 32 | 11 | 0.00237 | 0.07239 |
| id | road | 11 | 19 | 1 | 588 / 354 / 103 | 17 | 6 | 0.00577 | 0.07508 |
| id | road | 12 | 12 | 0 | 466 / 267 / 59 | 12 | 4 | 0.01219 | 0.07517 |
| id | road | 13 | 3 | 0 | 146 / 71 / 17 | 3 | 1 | 0.02357 | 0.08172 |
| id | road | 14 | 2 | 0 | 147 / 12 / 23 | 1 | 0 | 0.07029 | 0.10898 |
| id | road | 15 | 1 | 0 | 90 / 0 / 15 | 0 | 0 | 0.15211 | 0.06466 |
| id | road | 16 | 1 | 0 | 51 / 69 / 0 | 1 | 1 | 0.47181 | 0.07090 |
| id | torus | 8 | 29 | 9 | 467 / 193 / 152 | 19 | 4 | 0.00043 | 0.05608 |
| id | torus | 9 | 38 | 0 | 769 / 392 / 207 | 23 | 13 | 0.00095 | 0.05742 |
| id | torus | 10 | 38 | 0 | 1007 / 506 / 197 | 29 | 12 | 0.00235 | 0.06730 |
| id | torus | 11 | 19 | 0 | 629 / 296 / 120 | 13 | 6 | 0.00587 | 0.07889 |
| id | torus | 12 | 13 | 0 | 513 / 279 / 66 | 11 | 5 | 0.01398 | 0.08017 |
| id | torus | 13 | 3 | 0 | 163 / 47 / 24 | 2 | 1 | 0.02264 | 0.08790 |
| id | torus | 14 | 1 | 0 | 12 / 79 / 0 | 1 | 1 | 0.14075 | 0.06657 |
| id | torus | 15 | 1 | 0 | 88 / 4 / 13 | 1 | 0 | 0.18647 | 0.18754 |
| id | torus | 16 | 1 | 0 | 91 / 23 / 6 | 1 | 0 | 0.34005 | 0.17489 |
| id | uniform | 8 | 33 | 6 | 513 / 254 / 157 | 24 | 7 | 0.00041 | 0.05499 |
| id | uniform | 9 | 36 | 2 | 708 / 416 / 172 | 30 | 11 | 0.00097 | 0.06241 |
| id | uniform | 10 | 37 | 1 | 935 / 562 / 168 | 31 | 12 | 0.00241 | 0.06645 |
| id | uniform | 11 | 19 | 0 | 647 / 291 / 107 | 18 | 6 | 0.00575 | 0.06987 |
| id | uniform | 12 | 13 | 0 | 526 / 253 / 79 | 11 | 4 | 0.01141 | 0.07764 |
| id | uniform | 13 | 4 | 0 | 176 / 116 / 20 | 3 | 2 | 0.03700 | 0.08752 |
| id | uniform | 14 | 1 | 0 | 69 / 12 / 10 | 1 | 0 | 0.05390 | 0.10508 |
| id | uniform | 15 | 1 | 0 | 25 / 80 / 0 | 1 | 1 | 0.25751 | 0.08429 |
| id | uniform | 16 | 1 | 0 | 93 / 19 / 8 | 1 | 0 | 0.32651 | 0.17456 |
| spokes | spokes | 8 | 163 | 29 | 2749 / 840 / 975 | 76 | 35 | 0.00044 | 0.06160 |
| spokes | spokes | 9 | 173 | 19 | 3640 / 1680 / 908 | 120 | 45 | 0.00099 | 0.06486 |
| spokes | spokes | 10 | 180 | 12 | 4793 / 2328 / 979 | 137 | 52 | 0.00234 | 0.06159 |
| spokes | spokes | 11 | 95 | 1 | 3208 / 1459 / 558 | 69 | 31 | 0.00424 | 0.05868 |
| spokes | spokes | 12 | 64 | 0 | 2670 / 1152 / 402 | 51 | 22 | 0.01146 | 0.07030 |
| spokes | spokes | 13 | 16 | 0 | 781 / 374 / 93 | 15 | 6 | 0.03393 | 0.08434 |
| spokes | spokes | 14 | 8 | 0 | 446 / 226 / 56 | 5 | 3 | 0.08065 | 0.10360 |
| spokes | spokes | 15 | 4 | 0 | 246 / 151 / 23 | 4 | 2 | 0.16461 | 0.10828 |
| spokes | spokes | 16 | 4 | 0 | 299 / 149 / 32 | 2 | 2 | 0.47297 | 0.13497 |
| new | ring_perturbed | 8 | 74 | 22 | 1192 / 555 / 325 | 74 | 10 | 0.00043 | 0.05955 |
| new | ring_perturbed | 9 | 76 | 20 | 1730 / 615 / 391 | 76 | 12 | 0.00097 | 0.07006 |
| new | ring_perturbed | 10 | 92 | 4 | 2534 / 1152 / 454 | 92 | 28 | 0.00231 | 0.05870 |
| new | ring_perturbed | 11 | 46 | 2 | 1626 / 648 / 256 | 46 | 14 | 0.00432 | 0.05843 |
| new | ring_perturbed | 12 | 32 | 0 | 1371 / 549 / 192 | 32 | 11 | 0.00957 | 0.06788 |
| new | ring_perturbed | 13 | 8 | 0 | 415 / 158 / 51 | 8 | 3 | 0.02173 | 0.07872 |
| new | ring_perturbed | 14 | 4 | 0 | 255 / 75 / 34 | 4 | 1 | 0.07410 | 0.13176 |
| new | ring_perturbed | 15 | 2 | 0 | 131 / 66 / 13 | 2 | 1 | 0.23022 | 0.10742 |
| new | ring_perturbed | 16 | 2 | 0 | 155 / 71 / 14 | 2 | 1 | 0.45528 | 0.11853 |
| new | twin_symmetric | 8 | 74 | 22 | 1130 / 627 / 315 | 74 | 10 | 0.00044 | 0.05916 |
| new | twin_symmetric | 9 | 83 | 13 | 1660 / 979 / 349 | 83 | 19 | 0.00099 | 0.06688 |
| new | twin_symmetric | 10 | 92 | 4 | 2381 / 1364 / 395 | 92 | 28 | 0.00233 | 0.05976 |
| new | twin_symmetric | 11 | 48 | 0 | 1610 / 798 / 232 | 48 | 16 | 0.00437 | 0.06083 |
| new | twin_symmetric | 12 | 31 | 1 | 1288 / 590 / 168 | 31 | 10 | 0.01016 | 0.06878 |
| new | twin_symmetric | 13 | 8 | 0 | 381 / 205 / 38 | 8 | 3 | 0.02560 | 0.08347 |
| new | twin_symmetric | 14 | 4 | 0 | 216 / 136 / 12 | 4 | 2 | 0.07211 | 0.09712 |
| new | twin_symmetric | 15 | 2 | 0 | 124 / 79 / 7 | 2 | 1 | 0.22104 | 0.13318 |
| new | twin_symmetric | 16 | 2 | 0 | 143 / 87 / 10 | 2 | 1 | 0.50361 | 0.13455 |

**SOURCE.** Spokes is a small quantized mechanism analogue, not large-n extrapolation. New family combines symmetry-constrained twins and perturbed tied-window rings. One-third of *nominal* cases were assigned the all-one witness palette transform; deduplication and cone-domain restrictions change the actual literal coverage. Families are generated label-blind, not selected by how models scored. All matrices generated after FREEZE; all concealed matrices only after MODEL-LOCK.
