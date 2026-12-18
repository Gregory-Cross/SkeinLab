# Card 0006 results

**PASS.** Lemma KR-Q holds with a verified orbit quotient and the full transitive group. Both quotient builders agree, and the exact checker certifies rational ranks **114,114**, **1,383,525**, and **17,393,805** for t = 14, 16, 18. These are independent computational confirmations of the known formula, not new rank values in the literature.

**SOURCE.** Curticapean, Lindzey and Nederlof, [*A Tight Lower Bound for Counting Hamiltonian Cycles via Matrix Rank*](https://arxiv.org/pdf/1709.02311), Theorem 4.4 (accessed 2026-12-18), gives the sum of \(f^{2\lambda}\) over partitions \(\lambda\) of \(t/2\) not covering \((2,2,2)\). The card's prediction script computes that by a separate partition recursion and exact hook lengths. Each prediction below was written and hashed before the corresponding proposer/checker invocation. This is an order of prototype commands, not a blind replication or a project held-out look. The checker reads no predictions; the driver compares after it returns.

**SOURCE (cloud author runs).** Times are wall seconds from a monotonic clock, excluding interpreter startup and output serialization. Python uses only the standard library; matrix, rank, polynomial and prediction arithmetic are exact.

| t | States in quotient | Prediction | Checked rank | Kernel | deg(xq) | Proposer s | Checker s | Total s |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 1 | 1 | 0 | 2 | 0.000240 | 0.000050 | 0.000290 |
| 4 | 2 | 3 | 3 | 0 | 3 | 0.000192 | 0.000217 | 0.000409 |
| 6 | 3 | 15 | 15 | 0 | 4 | 0.000395 | 0.000221 | 0.000617 |
| 8 | 5 | 105 | 105 | 0 | 6 | 0.000486 | 0.000542 | 0.001028 |
| 10 | 7 | 945 | 945 | 0 | 8 | 0.001158 | 0.001391 | 0.002550 |
| 12 | 11 | 9,933 | 9,933 | 462 | 10 | 0.004090 | 0.004951 | 0.009042 |
| 14 | 15 | 114,114 | 114,114 | 21,021 | 13 | 0.012525 | 0.014465 | 0.026990 |
| 16 | 22 | 1,383,525 | 1,383,525 | 643,500 | 18 | 0.045024 | 0.059487 | 0.104511 |
| 18 | 30 | 17,393,805 | 17,393,805 | 17,065,620 | 20 | 0.133126 | 0.148854 | 0.281980 |

Run environment (logs/platform.log): Linux 6.18.64 x86_64, Python 3.12.16, git version 2.56.1. Debian release 13.7. Address-space cap 1 GiB; serial heavy checks. No tools installed.

## Controls and mutants

**SOURCE.** Five targeted tests passed (`logs/tests.log`). All ranks at t = 2 through 10 are full, taking one colored doubled edge as a 2-cycle. At t = 12, the polynomial, \(q(0)=180347394745958400\), \(u_0=8015439766487040\), 11 types, partner degree 3,840, 10,395 matchings, rank and kernel match the pinned certificate and the key values in [A6-R4 §5](https://github.com/Gregory-Cross/SkeinLab/blob/b60344156a4587c1e1152cdc756aac99da69b646/handoffs/A6-R4.md). `deg(xq)=10`, while \(q\) itself has degree 9. The original full row SHA-256 is not a digest of these quotient rows. No full-matrix run is implied by checking its represented support count.

**SOURCE.** The uncompressed reference enumerator compared all quotient entries through t = 12 in the targeted suite. An additional uncompressed t = 14 comparison is in `logs/t14-uncompressed.log`. Two word/completion builders are used in the delivery checker even at t = 18. Private review cross-checks independently recovered all three larger ranks and tested the transitivity requirement. These are not a project acceptance run.

**SOURCE.** All seven refusal deletion mutants were killed by the same reason-specific negative test used for the intact checker: T (invalid size/sort), S (malformed data), Q0 (zero constant), D (two computed constructions differ), A (wrong offered entry), O (wrong offered count) and K (wrong polynomial with nonzero constant). D is controlled by transiently replacing the second constructor output, not by changing the prediction or actual checker source. Mutants are compiled in memory and never installed.

## Reproduce

**SOURCE.** Put the three postimages in a scratch checkout of the pinned public commit. From its root use `python -B -m unittest discover -s tests -p test_krylov_orbit.py -v`. The size-12 test reads the pinned result JSON. For a per-size check put the delivery's `logs/measure.py` where it can be called from scratch, set `PYTHONPATH` to that checkout, and under the 1 GiB limit run `python -B measure.py predict 18 > prediction.json`, hash the file, then `python -B measure.py check 18 prediction.json > checked.json`. The logged prediction and checker rows are provided for all nine sizes. Test timings and JSON timings do not license a performance claim outside this host and corpus.

**NOT RUN.** Whole project suite, Windows runs, full-size dense H checks, a Gate review and stage integration. The uncompressed author-side control stops at t=14; the two compressed constructions and exact identity were run at all card sizes.
