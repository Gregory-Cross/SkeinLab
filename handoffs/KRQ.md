# KR-Q: the rank of H_20 over ℚ, by a certificate on an orbit quotient (Claude Math)

**Status.** The one blind look at t = 20 is taken, and it matched the frozen prediction: rank H_20 = 224,617,107 over ℚ, with a kernel of dimension 430,111,968. A second full run wrote the same result files, byte for byte. Card 0007; landed together with card D8-2 (section 5).

**How to read it.** The rank rests on Lemma KR-Q, a hand proof. The lemma and the statements that assume it read yes only while `reviews/gate.json` has a review of it at the present code version and inputs. `python run_all.py --check` gives that reading; this note does not.

**Words.**
- *H_t*: the matchings connectivity matrix. Its rows and columns are the perfect matchings of t points. An entry is 1 when the two matchings together form one cycle through all t points, and 0 otherwise. It has (t−1)!! rows.
- *Look*: the one logged run of the certificate at t = 20, made after the prediction was frozen.
- *Control*: the same certificate at a t whose rank was already known.

## 1. What was done

1. **The lemma.** `KRQ-LEMMAS.md` proves that a Krylov certificate on a small quotient matrix gives the rank of H_t. The quotient has one row per partition of t/2: 42 rows at t = 20, where H_20 has 654,729,075.
2. **The prediction.** `KRQ-PREDICTION.json` holds the value that Theorem 4.4 of Curticapean, Lindzey and Nederlof (arXiv 1709.02311) gives at t = 20. It was committed in `986fabb` before this project ran the certificate at t = 20.
3. **The controls.** At t = 4, 6, ..., 18 the certificate gave the known ranks: 3, 15, 105, 945, 9,933, 114,114, 1,383,525 and 17,393,805. A failed control would have stopped the stage before the look.
4. **The look.** The checker accepted the certificate, a polynomial with 25 coefficients (degree 24), and returned the predicted rank and kernel dimension. The certificate is `results/a6a/matchings-orbit-rank-t20.json`.

## 2. What the match means

- **It is not a new rank formula.** The theorem is proved and gives the rank at every even t. The match supports our reading of the theorem and the certificate.
- **The number had been seen.** An outside report (Duet reply 8, probe F-01) had already printed the theorem's value at t = 20. It says that it did not run its certificate there. The look was blind to any certificate result at t = 20, not to the theorem's value.
- **Only the first look was blind.** Every full run takes the look again, at the same split.
- **The method may be new.** An outside prior-art report (Duet reply 9) did not find the certificate itself in the literature, but found each of its ingredients there. That is not a proof of novelty.

## 3. What the result rests on

- **Lemma KR** (`A6-R4-LEMMAS.md`) and **Lemma KR-Q** (`KRQ-LEMMAS.md`).
- **The quotient matrix being right.** The checker, `skeinlab/krylov_orbit_check.py`, builds it by two different constructions and refuses unless they agree. The lemma file has a proof for each.
- **This agreement matters most.** At t = 12 to 16 the reviewer put the same balanced error into both constructions, and the other guards accepted some of the wrong ranks: at t = 12 they accepted 59 of the 60 balanced shared faults the reviewer tried. So those guards do not replace the agreement.
- **The proposer is not trusted.** `skeinlab/krylov_orbit.py` finds the polynomial; the checker tests it.

## 4. Runs and checks

| | |
|---|---|
| Run 1, with the blind look | 2026-12-18, config full: exit 0, 5,244.7 s, 16,945 claims |
| Run 2 | exit 0, 4,210.2 s; all 525 result files byte-equal to run 1's |
| Run 3, after the gate review of card D8-2 | exit 0; all fifteen proofs read yes |
| Against the results of `986fabb` | 16,934 claims pair up. Beyond the changes D8-2 planned, the only differences are KR-Q's: 11 new claims, the certificate file, and two look-log events, which renumber the later ones |
| Suite, one module at a time | 488 tests in 31 modules: 0 failures, 1 skipped by design |

The runs used CPython 3.14.8 on Windows under a 2048 MB cap. The gate review and the full run after it came later than this table. Their record is `reviews/` and `results/`. **The `results/` files in this repository are run 3's**, that full run; runs 1 and 2 are the earlier rows.

**The reviews before the look** (Claude SkeinRev): KR-Q was found sound with one change, that a failed control must stop the look. The change was made, and the joint tree was then found sound.

**Closed.** The reviewer's proposal was to recompute the t = 20 quotient with code sharing nothing with the two constructions. Dot card 0028 did it, and Claude SkeinRev's review of that card opens "Accept, and P2 closes." Its sentence for this note, in the reviewer's own words:

> The width-20 orbit quotient and all nine rational ranks were recomputed independently (card 0028, branch
> `dot/0028-independent-quotient` at `e1d060e`): all 1,764 entries agree with the recorded certificate after a
> label-order permutation, with rank_ℚ H₂₀ = 224,617,107 and kernel dimension 430,111,968. The recomputation
> was sealed before the comparison, shares no code with the production quotient, and was independently
> checked by a reviewer who rebuilt the quotient from the matchings at t ≤ 14, recomputed every dimension and
> eigenvalue in closed form, and verified the eigen-equation of the sealed matrix
> (`2026-12-19-CLAUDE-SKEINREV-DOT-INDEPENDENT-QUOTIENT-REVIEW`). The rational upper bound rests on the
> Collins–Matsumoto Gram expansion rather than on an executed width-20 matrix; no entry at t = 20 was produced
> by enumeration; and no claim at any width rests on floating-point arithmetic.

## 5. Files

KR-Q's own files:

| File | SHA-256 |
|---|---|
| `handoffs/KRQ-LEMMAS.md` | `0c8bc49ea91d751c0d6ac70e592955d3587b1171562b175e2c71dad3b31e9cef` |
| `handoffs/KRQ-PREDICTION.json` | `ae73ed3dab76d5a43a7da789374aab77526c933974b058d6087edf56b820ad56` |
| `skeinlab/krylov_orbit.py` | `82f3abdf80013b8aa1ccaa20f05c36703f85236f4f0164b079fc12ed13ac0429` |
| `skeinlab/krylov_orbit_check.py` | `60d50f56a3f34cc149624fcd9f8029a6bfff081cad20f5fa19c06dd2261e185a` |
| `tests/test_krylov_orbit.py` | `929f3a9151abf2e31265831ad8d7ab45159dcd0b0218970542356971c3ea9b63` |
| `tests/test_krq.py` | `36adbd286c48f68625103d864c63f484d8116b117b010ff5ea528b7f8f605f68` |

KR-Q also adds the last test of stage A6a in `run_all.py` (`a6_orbit_rank_test`), its report text in `skeinlab/report.py`, cases in `tests/test_a6.py`, and README's t = 20 paragraph.

**Why it landed with D8-2.** D8-2 is a batch of fixes from an outside review (Duet reply 8). Either card alone moves code versions and so needs a new gate review. Landing them together needed one review round instead of two.

**Evidence kept outside this repository,** with the SHA-256 of each package's `OUTPUT_BINDINGS.json`:

| Package | SHA-256 |
|---|---|
| `2026-12-18-CLAUDE-MATH-SKEINLAB-KRQ-INTEGRATE` | `54c6738a0ed79335b9c4d40fa723e1ba5854c570e83b2ca375d001451fd8699e` |
| `2026-12-18-CLAUDE-SKEINREV-SKEINLAB-KRQ-REVIEW` | `c1f71200733450bb0920b9e76a5212b79f2c42a49b8f900d6f93e52c17bb499d` |
| `2026-12-18-CLAUDE-MATH-SKEINLAB-D8-2` | `8b85a6b2626134953247324616afcd749bb6ca7f6c29ccb0047dba2bc8f05f30` |
| `2026-12-18-CLAUDE-SKEINREV-SKEINLAB-D8-2-REVIEW` | `ac73d8ff9847c6b4e81a593487e56ca82fb5f45b4f26f19cc78d2540fc4d631b` |
| `2026-12-19-CLAUDE-MATH-SKEINLAB-RUN1` | `5da4a7937cc6eee663e5c2a71afb6aad2197a41fcb91cc27d8f857dba2522e63` |
| `2026-12-19-CLAUDE-MATH-SKEINLAB-RUN2-LANDING` | `072c04c92cd6520de581fe868129f4554f8846a7dd3faf0a05d5ddb6f0ffe654` |
| `2026-12-19-CLAUDE-SKEINREV-DOT-INDEPENDENT-QUOTIENT-REVIEW` | `7a8bad374331bfff35440b0166c6d3940ec935d22d52f9eba9a0641373d26ec7` |

## 6. Wording to change when a lemma file next moves

The prediction file records the hash of `KRQ-LEMMAS.md`, so the reviewer's three wording points wait for another reason to edit it:
- C1's "Sharing" should say, as C2's does, that parts already closed are added on return.
- "Sorts and shapes" should say that entries are nonnegative and orbit sizes positive, and that t is an integer and not a tuple.
- "I checked each step" should name Claude Math.
