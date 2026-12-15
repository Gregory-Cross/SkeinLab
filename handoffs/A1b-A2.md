# Handoff: A1b (larger census) and A2 (algebra, refutation, held-out prediction)

**Status: A1b and A2 complete.** 77 tests pass. Two full runs are byte-identical (165 files). `run_all.py` takes 319 s.

- **Held-out prediction:** all nine structured parameters predict every held-out pair exactly, at every k (0 failures). The random control fails on every held-out × held-out pair.
- **Algebra:** closure, commutativity and associativity hold for all 36 structured (parameter, k) bases.
- **Refutation pairs:** found for 31 of 36 cases. The other 5 read unknown at this census.

## Points for the coordinator, with the assumption I worked on

1. **The held-out separation rests on how the code is arranged, not on the protocol** (INFERENCE: it would matter only for an adaptive discovery step, and the current one is fixed). In the same run, A1b's full-census tables evaluate the held-out pieces, for the ranks, before A2's look. A2's discovery code reads only discovery indices until `HeldOut.look()` returns the held-out list. The basis rule is deterministic and does not read held-out rows. A strict separation, in which no held-out value is computed before the look, needs A2 to run before A1b, or in a separate process. New idea 3 below.
2. **The census rule is now n ≤ 5 for every k** (N = 119, 290, 648, 1088), as the card asks. k = 4 still has at most one interior vertex. The random control runs on the first 300 graphs in census order when N > 300 (k = 3, 4). Its claims name that subset (`census-subset:…`) as their scope.
3. **Algebra budget.** I first capped the basis size at 24. That number was my own placeholder, and it skipped Hamiltonian cycles at k = 4 (r = 29). I raised it to 32, which covers every basis in this run, and recorded it as a budget, not a derived limit. Above the cap the algebra claims read unknown (budget).

## Commands (from C:\SkeinLab, each under run_capped.py, one at a time)

| Command | Result |
|---|---|
| `python -B -m unittest discover -s tests` | 77 tests, OK |
| `python -B run_all.py`, twice | exit 0 both times; 319.3 s and 319.8 s wall clock; identical results-tree digests; no cap hit |

Time split for one run:
- census, value tables and all ranks: about 205 s;
- A2 at k = 4: about 115 s;
- the k = 4 value table alone: 1.18M gluings, which fall into 23,106 isomorphism classes; about 47 s.

`results/` is 5.8 MB. The tables, certificates and A2 files are gzip files with mtime 0.

## What changed

- **`linalg_check`.**
  - The Q minor is checked as det mod 2^31 − 1 by Bareiss in GF(p). It falls back to integer Bareiss when the residue is 0. A test covers a minor whose determinant equals that prime.
  - Recombination now runs as vector operations at C speed.
- **`linalg`.** GF(2) rows are bitsets. GF(p) coefficients are carried through the elimination, and Q uses an integer inverse.
- **Tables.** A canonical-form value cache. It is sound without trusting that the canonical form is complete: `canon_mgraph` always returns a relabelling of its input, so a cache error is impossible, only a cache miss. Every entry is still computed from both sides, and all 40 tables are symmetric.
- **`params`.** Hamiltonian cycles gain a cut-vertex shortcut that returns 0.
- **New code and tests.** New: `skeinlab/algebra.py` and `tests/test_a2.py`. The report gains the A2 sections and the stored-answer refusal.

## Rank tables over Q (A1 against A1b)

Each value is the exact rank of the finite table, a lower bound on the connection rank.

| parameter | k=1 | k=2 | k=3: A1 (N=72) → A1b (N=648) | k=4: A1 (N=64) → A1b (N=1088) |
|---|---|---|---|---|
| colourings q=2 / 3 / 4 | 1/1/1 | 2/2/2 | 4/5/5 → 4/5/5 | 8/14/15 → 8/14/15 |
| independent sets | 2 | 4 | 8 → 8 | **12 → 16** |
| matchings | 2 | 4 | 8 → 8 | **8 → 16** |
| perfect matchings | 2 | 4 | 8 → 8 | **8 → 16** |
| spanning trees | 1 | 2 | 5 → 5 | 14 → 14 |
| acyclic orientations | 1 | 2 | 5 → 5 | 15 → 15 |
| Hamiltonian cycles | 2 | 3 | 8 → 8 | 29 → 29 |
| random control | 119 | 290 | 72 → 300 (subset) | 64 → 300 (subset) |

- **What grew.** Only at k = 4, where interior vertices first appear: independent sets, matchings and perfect matchings rose to 16 = 2^k. Nothing grew at k = 3, whose census went from 1 to 2 interior vertices.
- **The finish check is unchanged.** The colourings ranks equal the partition counts in all 12 cases.
- **Other data, for A5 and not evidence** (INFERENCE):
  - acyclic orientations follow 1, 2, 5, 15, the Bell numbers;
  - spanning trees reach 14 at k = 4, one below Bell(4) = 15; whether that is census-limited is unknown.
- **GF(2) ranks.** The random control's GF(2) ranks are 117, 290, 296 and 297. The other GF(2) and GF(2^61−1) ranks are in REPORT.md.

## A2 results

**Split.** A piece is held out iff int(SHA-256(canonical JSON [n, edges])) mod 4 = 0.

| k | discovery / held out |
|---|---|
| 1 | 94 / 25 |
| 2 | 219 / 71 |
| 3 | 497 / 151 |
| 4 | 824 / 264 |

The random control uses its own split of its subset: 231 / 69 at k = 3 and 236 / 64 at k = 4.

**Basis and prediction.**
- The basis is the set of basis rows of the certified Q rank of the discovery block, and M is the basis × basis block. M is nonsingular by a lemma (symmetric T) and is also checked by Bareiss.
- The prediction f(glue(G, H)) = v(G) M⁻¹ v(H)ᵀ was frozen as a `conjecture` claim, scoped to the discovery census.
- There was one look per k, logged with its 10 frozen query ids.

**Held-out pairs checked exactly; failures are 0 for all nine structured parameters at every k.**

| k | held-out × held-out pairs | non-trivial held-out × discovery pairs | random control, HH failures / pairs |
|---|---|---|---|
| 1 | 325 | 2,300 to 2,325 | 325 / 325 |
| 2 | 2,556 | 15,265 to 15,407 | 2,556 / 2,556 |
| 3 | 11,476 | 73,839 to 74,443 | 2,415 / 2,415 |
| 4 | 34,980 | 209,880 to 215,424 | 2,080 / 2,080 |

- The pair counts vary by parameter because pairs with a basis piece are excluded. Those pairs hold by construction.
- The random control's basis is every discovery piece. Its summary therefore stores the answers, it has 0 non-trivial held-out × discovery pairs, and the report labels it "stores the answers".

**Algebra.** The products are gluings that keep the boundary. The structure constants were checked on every discovery column:
- closure holds for all 36 (parameter, k) bases, including Hamiltonian cycles at k = 4 with r = 29;
- commutativity and associativity are exact on all r^3 triples.

**Refutation pairs (closure witness against storing only the count).**
- Found for 31 of 36 cases, each re-checked by evaluating the parameter directly on the actual graphs.
- Unknown at this census: k = 1 colourings q = 2, 3, 4, spanning trees and acyclic orientations.
  - INFERENCE: these five k = 1 tables have rank 1, and each parameter is multiplicative across a cut vertex up to a constant. So the count determines every gluing, and no witness exists in any census. They are recorded as unknown, as the card requires.

**Stored-answer refusal.** `report.check_scope` refuses a prediction summary presented as a finding when its basis size is at least its discovery size. It recomputes this from the sizes and does not trust the claim's flag. Four tests cover it.

## Not done

- Independent review of the changed `linalg_check` (mod-prime minor, vectorised recombination), and of `algebra.prediction_check` before anything is called a finding (PLAN section 8).
- The algebra's unit and identity element, and its interpretation as a quotient algebra beyond the basis checks.
- The boundary-connected census (proposal 2), held over for A5.
- No literature check.

Suggested edits to README and PLAN, for the coordinator:
- README status: "A0–A2 built".
- PLAN section 3, A2: say that held-out × discovery pairs with a basis piece are trivially predicted and must be excluded from the evidence.

Lessons: a value cache keyed by a canonical form is safe even when the canonical form is untrusted, if the key is itself an isomorphic relabelling of the input: errors can then only be cache misses (`skeinlab/tables.py` docstring; 1.18M gluings at k = 4 reduce to 23,106 classes).

New ideas:
1. (PROPOSED; A5, claims) Turn "unknown at this census" for refutation pairs into a proved no where the table has rank 1 and the row of G is a certified multiple of f(G). The record would be a factorisation certificate T = c·u·uᵀ with u a function of the count.
2. (PROPOSED; A5, census) Budget the census by interior vertices rather than by n. n ≤ 5 gives k = 4 only one interior vertex. An m ≤ 2 interior census, restricted to boundary-connected graphs (proposal 2), would test whether Hamiltonian cycles (29) and spanning trees (14 against Bell 15) grow.
3. (PROPOSED; run_all, held-out protocol) Run A2's discovery step and the look in a process that never computes held-out rows before the look. Compute the held-out values only from the list the look returns. This makes the protocol, not code arrangement, the separation.

Needs the coordinator:
- accept or reject the code-arranged held-out separation (point 1), or order new idea 3;
- independent review of the checkers before any write-up;
- whether to commit 5.8 MB of results.

Bindings (written by script at 2026-12-15T16:31:17-06:00):

- results/claims.jsonl SHA-256 `d4654f13cc0d256496c179ac57759fd0df0a2e3839fc286a4c625c41661b2172`
- results/REPORT.md SHA-256 `42ca825c57bde1ba508743170ec1f7ca7f3267e5720ca3c3069dc86af00529dc`
- results/holdout_log.jsonl SHA-256 `95f71e7316e8647084398eb04286aef5630c65d713cfb829702b80f8d46f9d1c`
- results tree digest (165 files; SHA-256 over relative path + file SHA-256, sorted) `518c61199e71b70c4e2c404bffe4bc4877c3e5702bcd43187e856f05069272b9`
- run_all.py SHA-256 `fce5be684582eae1deb43f124a8268a51dfa760951d3fc72a6c113fd371982df`
- skeinlab/linalg_check.py SHA-256 `fb3891126d26b354f9848feddb933a6931213f39873490edd8b86ca28d5f0481`
- skeinlab/algebra.py SHA-256 `b4a8fd308195b2937c88aee192a7e6b0c39c321408d814a28a772b71115bd42a`
