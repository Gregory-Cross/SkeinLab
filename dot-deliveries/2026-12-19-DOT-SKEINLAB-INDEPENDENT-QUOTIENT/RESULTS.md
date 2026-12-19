# Verified: the width-20 quotient matches entry for entry after reindexing, and rank H₂₀ over ℚ is 224,617,107

**SOURCE.** The 42×42 matrix and all nine rank values were committed before comparison with SkeinLab's recorded outputs. No normalization change was needed. The raw ordering differs; [COMPARE.md](COMPARE.md) gives the permutation and SHA-256 receipt. Of the 42 isotypes, 26 have nonzero eigenvalues; the full matching space has 654,729,075 dimensions and the kernel has 430,111,968.

| t | Quotient dimension | ℚ rank | Direct full H modular rank (each of three primes) |
|---:|---:|---:|---:|
| 4 | 2 | 3 | 3 |
| 6 | 3 | 15 | 15 |
| 8 | 5 | 105 | 105 |
| 10 | 7 | 945 | 945 |
| 12 | 11 | 9,933 | 9,933 |
| 14 | 15 | 114,114 | Not run |
| 16 | 22 | 1,383,525 | Not run |
| 18 | 30 | 17,393,805 | Not run |
| 20 | 42 | 224,617,107 | Not run |

**SOURCE.** (a) Enumerated every candidate matching through t=18. A separate, full H implementation agreed on every row's orbit bucket counts at t=4,6,8,10. (b) The colored-multigraph BEST formula and coarsening inversion reached t=20 without enumerating candidate matchings. (a) and (b) agree exactly at all eight overlapping widths. At t=20 the formula visited 4,870,950 color graphs; degree-two contraction left at most five vertices per nontrivial core. The local recorded run spent 466 ms on t=20; this is an author timing, not a benchmark against production.

**SOURCE.** R1 verified the labeled zonal/Jack eigenbasis and every coordinate of every exact eigen-equation through t=20. R2 independently used full-matrix modular lower bounds through t=12 and exact integer Gram-polynomial expansions and a rational kernel projector through t=20. The coefficient/label/dimension outputs agree. As a further algebraic check, the R1 basis with R2 scalars reconstructs every quotient entry by an exact weighted-projector sum. The R2 direct backend used binary64 only as a provably exact modular carrier within quantified bounds; a separate integer-only elimination control repeated all three prime ranks through t=10. R1 and the large-width analytic R2 calculations use exact integers or fractions. Dense direct runs above t=12 were not run; materializing t=14 alone as a byte-per-entry matrix would require more than 18 GB.

**SOURCE.** The independent checker passed nine unit tests and all nine full spectral records. On the t=20 record it refused a forged eigenvalue, a compensated wrong pair of hook multiplicities, and a swap of two eigenvectors at the same eigenvalue. In each case removing only the relevant check let the corresponding forgery pass. It verifies the eigendata of a supplied quotient; it does not establish the quotient's origin.

**INFERENCE.** This rules out a wrong cut of the recorded width-20 quotient of the kind detectable by an independent entrywise reconstruction. It is not a blind value prediction, a review of the production checker, or a new rank formula. The independent evidence is the combination of new code, a closed count from Euler circuits, two rank computations, and a pre-comparison seal.
