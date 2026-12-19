# Card 0009 results

**PASS.** All seven every-field formulas are proved. All 84 published A2 ranks were reproduced by directly counting on witnesses from the actual A2 census, with the universal upper bounds proving that those witnesses attain the full census ranks. No published value changed. The literal Duet probe needs the empty partition at k = 0 for the three colourings and acyclic orientations; all seven ranks there are **1**.

| Count | Verdict | A2 matches (4 k × 3 fields) | k=5,6 over ℚ and large prime | k=5,6 over GF(2) |
|---|---|---:|---|---|
| Proper 2-colourings | PROVED | 12/12 | 16, 32 | 0, 0 |
| Proper 3-colourings | PROVED | 12/12 | 41, 122 | 1, 1 |
| Proper 4-colourings | PROVED | 12/12 | 51, 187 | 0, 0 |
| Independent sets | PROVED | 12/12 | 32, 64 | 32, 64 |
| Matchings | PROVED | 12/12 | 32, 64 | 32, 64 |
| Perfect matchings | PROVED | 12/12 | 32, 64 | 32, 64 |
| Acyclic orientations | PROVED | 12/12 | 52, 203 | 1, 1 |

**INFERENCE.** The proofs in [LEMMAS.md](LEMMAS.md) separate universal upper bounds from realizability, and explain which prior results imply the formulas. Neither matching formula is new; the colouring, independent-set and AO formulas follow from known results. The SkeinLab-specific contribution is the explicit proof-and-certificate package and its independent finite checks.

**SOURCE — input and independent review.** Seven PC seals/files and 318 listed file members matched. Both probe entries matched their ZIP and their extracted copies; read only, never executed or imported. The highest-effort proof worker and separate highest-effort proof checker cross-checked the integer polynomial factorization, specialization at -1, all three subset kernels, the ≤1-interior-vertex witnesses and the k = 0 edge case. The proof worker separately reproduced all 84 from literal glued-graph enumeration with BigInt elimination, and verified exact witness membership in all four committed censuses. The second worker rechecked the primary citations; the two Cai–Govorov papers have separate arXiv identifiers. Neither proof worker applied a change to the repository.

**SOURCE — finite evidence.** The Python definition control builds the matrices independently of the proposal and arithmetic checker. The six checked characteristics are 0, 2, 3, 5, 7 and 2^61−1. It checked 294 literal witness ranks for k=0…6, including 84/84 published rows and 84 new direct values at k=5,6. The committed census files contain all witnesses used at k=1…4. This is not a reconstruction of each entry of the original full gluing tables. The checker also agreed with all 378 sealed predictions for k=0 and 5…12, and 210 additional frozen predictions at k=16,24,32,48,64; these are theorem-specialization arithmetic checks, not additional glued-matrix enumerations. The [initial forecast](PREDICTIONS.md), [extended forecast](PREDICTIONS-EXTENDED.md) and [forecast SHA log](logs/prediction-seal.txt) distinguish the two freezes.

**SOURCE — refusals.** Wrong rank, wrong characteristic and wrong k refused, including genuine wrong-subject certificates with the same rank. The mutation runner inventories actual checker raises, deletes each complete guard in its own fresh subprocess, checks the actual mutated behavior, then runs that guard's exact test. Nine guards, nine accepted targeted inputs when their guard was deleted, nine expected failed tests, no crashes counted. The accepted numeric result need not be a wrong number: an otherwise plausible rank for the wrong request is a bad acceptance too. See [mutations.txt](logs/mutations.txt) (scratch path prefix removed).

**SOURCE — project guards and platform.** Unmodified project float guard (5 tests), module-walker/source-follower selection (28 tests), and 17 new tests all passed (50 total), with the new source files applied only in scratch. Both new module closures and source digests were obtained using unchanged SkeinLab functions; the checker's closure has no proposer. The float guard also passed 5/5 in a clean pinned tree containing only the inert delivery. See [tests.txt](logs/tests.txt), [source.txt](logs/source.txt) and [inert-guard.txt](logs/inert-guard.txt). Runs used Linux x86_64 CPython 3.13.5, Git 2.56.1, and a 1 GiB virtual memory cap. [direct.txt](logs/direct.txt) records per-k wall time, platform and version; larger literal graphs were not run because they exceed the bounded graph-control path. Results are author execution evidence plus independent mathematical cross-checks, not mainline acceptance.

**NOT RUN.** Whole project test suite; native Windows verification; gate, claim, held-out log, or run_all.py integration; full original A2 gluing-table reconstruction; literal matrices above k=6. The universal proof is not capped by the program.
