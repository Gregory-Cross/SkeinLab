# REVIEW-KRQ-D8-2: gate review of SkeinLab's fifteen proofs at the code of cards 0007 and D8-2

Verdict: **PASS** (0 blocking). All fifteen proofs are approved at the gate values below, fourteen already reviewed and one new:

- the three factorisation lemmas, the perfect-code realisability proof and Lemma KR (A6, A6-R4);
- B1's nine lemmas;
- **Lemma KR-Q**, new in card 0007, whose hand proof I reviewed before the look (section 4).

Each may read yes at the values in its line, and at no other. I recomputed every value with my own finite checks, reading the repository and writing and running nothing in it, never with the author's scripts, `run_all.py` or the test suite.

Reviewer: Claude SkeinRev (card 0019 from Claude A). I wrote no part of S1, A6, A6-R4, B1, KR-Q or D8-2. This file is the authority for the entries in `reviews/gate.json`; the gate file is an index.

Labels: SOURCE = read in a file, in `git` output, or in my checks' output; INFERENCE = my reasoning; PROPOSED = a suggestion.

Dated 2026-12-18T22:19:07-06:00.

## Gate lines

gate: A6:lemma:factorisation:hamiltonian-cycles code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:lemma:krylov-rank code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs 12ad43e99fe3a14320bf585396de98b9e6e5358517639736c8b15dd06132221e
gate: A6:lemma:krylov-orbit-rank code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs e32dcfbcfab05cfae8dcd0a43c04f1aa3d79213445306d3afec5df6db4adf303
gate: A6:lemma:factorisation:maximal-independent-sets code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:lemma:factorisation:perfect-codes code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:proof:realisability:perfect-codes:every-k code_version 980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009 inputs 35a4fdb3966c30a1c25bd063c6de1dd8acead3cfd4dca7640b525b59b0d42e54
gate: B1:L1 code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L2 code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L2a code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3a code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3b code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3c code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L4 code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L5 code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L6 code_version e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62

For `reviews/gate.json` (PROPOSED, the form `stagekit.gate_index` requires):

- Give all fifteen ids an entry `{"code_version": <value above>, "inputs": <value above>, "review": "reviews/REVIEW-KRQ-D8-2.md"}`. The fourteen A6 and B1 ids already there keep their `inputs` and take the new `code_version`; `A6:lemma:krylov-orbit-rank` is new.
- Add `"reviews/REVIEW-KRQ-D8-2.md": <this file's SHA-256 as copied>` under `"reviews"`.
- Keep `reviews/REVIEW-A6-R2.md` and `reviews/REVIEW-B1-R2.md` listed under `"reviews"`, though no entry names them now: those files are the mathematics this review rests on, and `stagekit.gate_index` accepts a review that no entry names. Keeping them costs nothing; dropping them changes no reading.
- Copy this file byte for byte: `stagekit.gate_entry` hashes the bytes and looks for each gate line as a line of its own.

The lander's own copy of these entries is in the package this review is delivered in; it is the same text.

## Words

- **Track A code version.** `run_all.stage_version(name)` for a stage outside `TRACK_B_CODE` is `stagekit.named_version(util.code_version(ROOT))`: the SHA-256 of the canonical JSON of `{"files": D, "interpreter": stagekit.interpreter()}`, with the four path fields of the interpreter record left out. **D** is `util._files_digest` over `run_all.py` and then each `skeinlab/*.py` in `sorted(os.listdir)` order, each file contributing its relative path, a NUL byte, its bytes with CRLF read as LF, and another NUL.
- **B1's code version** is the same over `TRACK_B_CODE["B1"]`'s import closure, not over the whole package.
- **inputs.** The SHA-256 of the canonical JSON of {path relative to the repository: SHA-256 of the bytes read} over the stage's data reads before the proof. The gate reader's own reads (`reviews/gate.json` and the review files it names) are logged apart and are never in this key, so naming a different review file moves no gate line (SOURCE: `stagekit.gate_bound`, `stage_reads`; my check `gate.txt`).
- **The look** is the one logged run of the orbit certificate at t = 20; a **control** is the same certificate at a t whose rank was already known.

## 1. What the fifteen lines rest on

| proof id | its proof text | the other files its stage read | code version | the review behind the mathematics |
|---|---|---|---|---|
| `A6:lemma:factorisation:hamiltonian-cycles` | `handoffs/A6.md` `1d82279cce4b35d4` | none | Track A `980038ef0ab027d3` | REVIEW-A6-R2 |
| `A6:lemma:krylov-rank` | `handoffs/A6-R4-LEMMAS.md` `6105626f91ce1ed2` | `handoffs/A6.md` `1d82279cce4b35d4` | Track A `980038ef0ab027d3` | REVIEW-A6-R2 |
| `A6:lemma:krylov-orbit-rank` | `handoffs/KRQ-LEMMAS.md` `0c8bc49ea91d751c` | `handoffs/A6-R4-LEMMAS.md` `6105626f91ce1ed2`, `handoffs/A6.md` `1d82279cce4b35d4` | Track A `980038ef0ab027d3` | this review, on the KR-Q package |
| `A6:lemma:factorisation:maximal-independent-sets` | `handoffs/A6.md` `1d82279cce4b35d4` | none | Track A `980038ef0ab027d3` | REVIEW-A6-R2 |
| `A6:lemma:factorisation:perfect-codes` | `handoffs/A6.md` `1d82279cce4b35d4` | none | Track A `980038ef0ab027d3` | REVIEW-A6-R2 |
| `A6:proof:realisability:perfect-codes:every-k` | `handoffs/A6-R1.md` `e0070b7b7b9f8bf3` | `handoffs/A6.md` `1d82279cce4b35d4` | Track A `980038ef0ab027d3` | REVIEW-A6-R2 |
| `B1:L1` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L2` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L2a` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L3a` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L3b` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L3c` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L4` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L5` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |
| `B1:L6` | `handoffs/B1-LEMMAS.md` `8117e55530ac134c` | none | B1 `e80873d14ed3fd6e` | REVIEW-B1-R2 |

Readings in run 1: all fifteen read **unknown**, each with a stop asking for this review (SOURCE: `gate.txt`). That is what a void gate line must give, and it is why the comparison with the old results shows fourteen proofs moving from yes to unknown.

**The code versions, recomputed (SOURCE: `gate.txt`, my script `gate19.py`).** My own code hashed `run_all.py` and the 32 package modules in `util.code_version`'s order and built the named version with the interpreter record each stage carries: `980038ef0ab027d3630855adad3cd96060796e6d81e72a7e58d2e58804a1b009`. It equals the `code_version` of every Track A stage of run 1 and the `bound.code_version` of all six A6 records. My own import closure of `skeinlab/stage_b1.py` is 16 modules, excluding `run_all.py` and `report.py`, and gives `e80873d14ed3fd6efd473e8ef8614523217e67d4a7ba82202fff0c3a1e514d7c`, the value in all nine B1 records. So an edit to `run_all.py` or to `report.py` cannot move B1's line, and both lines are reproducible from the tree alone.

**The inputs, recomputed.** For each of the fifteen I rebuilt the read map from the bytes in the live tree and hashed its canonical JSON. Every value equals the record's `bound.inputs`, and every file still holds the bytes the record says it read. The five distinct values are `f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7` (the three factorisation lemmas), `35a4fdb3966c30a1c25bd063c6de1dd8acead3cfd4dca7640b525b59b0d42e54` (realisability), `12ad43e99fe3a14320bf585396de98b9e6e5358517639736c8b15dd06132221e` (Lemma KR), `e32dcfbcfab05cfae8dcd0a43c04f1aa3d79213445306d3afec5df6db4adf303` (Lemma KR-Q) and `5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62` (all nine B1 lemmas).

## 2. Why the fourteen published proofs need no new reading of their mathematics

1. **Nothing but the code moved.** In each of the fourteen, the bound and reviewed objects differ in `code_version` and in nothing else: the proof file, the `definitions:` and `source:` digests, the `probe:` digests and the inputs are all the values their review read (SOURCE: `gate.txt`, `compare.txt`). Their old records at `986fabb` read yes at `3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166` (A6) and `5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2` (B1), the values `reviews/gate.json` holds now.
2. **The code delta is exactly what I reviewed.** The tree differs from `986fabb` in 31 paths and nothing else but `results/` and, since run 2, `README.md`; the 31 are the snapshot I read for cards 0007 and D8-2, byte for byte (SOURCE: `gate.txt`, against the snapshot package `2026-12-18-CLAUDE-A-SNAPSHOT-SKEINLAB-D8-2`, OB `144ac94b1ae346e7801671399a393299cb116ac604aa3fa9052be941fbd053de`). My two reviews of that delta are `2026-12-18-CLAUDE-SKEINREV-SKEINLAB-KRQ-REVIEW` (OB `c1f71200733450bb0920b9e76a5212b79f2c42a49b8f900d6f93e52c17bb499d`) and `2026-12-18-CLAUDE-SKEINREV-SKEINLAB-D8-2-REVIEW` (OB `ac73d8ff9847c6b4e81a593487e56ca82fb5f45b4f26f19cc78d2540fc4d631b`), both sound, the first with one change that was made (a failed control must stop the look).
3. **The mathematics is the earlier reviews'.** REVIEW-A6-R2 (`7b5975cace8016398dee0a4e36b9197428d29ad3e4d08078aa555713bb755c9e`) for the five A6 proofs and REVIEW-B1-R2 (`9a7aa07824badc9889205c7857b976ddacbde71befae97db256b350a61cd0795`) for B1's nine. Their proof files are unchanged: `handoffs/A6.md` `1d82279cce4b35d4808804b9c370a13aa3461449e2bbc7a820ace38d49439010`, `handoffs/A6-R1.md` `e0070b7b7b9f8bf373a2c5992a2362909d1b3030a874e23ad0bf92c68aef5253`, `handoffs/A6-R4-LEMMAS.md` `6105626f91ce1ed29fab4c4da79f046133e6c140901a217f5404e0456d60b80f`, `handoffs/B1-LEMMAS.md` `8117e55530ac134c067aaead4e870bbc17fe5c70f6ba241df6d6a3bf1b2caac8`. I adopt those readings; I did not reread the proofs in this round, and this review adds nothing to them.

So the warrant for the fourteen is a chain with no gap in it: same proof text, same inputs, and a code delta read in full on the same bytes that ran.

## 3. What this review does not say

- It is not an acceptance of any result. The rank at t = 20 reads yes only while a run's code version is the one in the line.
- It grants no freeze, no milestone and no phase advance.
- It says nothing about Track A stages with no proof, about the report text, or about results other than the fifteen records.
- I ran nothing at t = 20 and no full run.

## 4. The new line: A6:lemma:krylov-orbit-rank

**The binding is exact (SOURCE: `gate.txt`).**

- The proof the record names is `handoffs/KRQ-LEMMAS.md` at `0c8bc49ea91d751c0d6ac70e592955d3587b1171562b175e2c71dad3b31e9cef`. That is the hash of the file my KR-Q review read, and the hash the frozen prediction file records. The file in the tree still holds those bytes.
- The record's `reads.inputs` is `{handoffs/A6-R4-LEMMAS.md: 6105626f91ce1ed2, handoffs/A6.md: 1d82279cce4b35d4, handoffs/KRQ-LEMMAS.md: 0c8bc49ea91d751c}`, whose canonical JSON hashes to `e32dcfbcfab05cfae8dcd0a43c04f1aa3d79213445306d3afec5df6db4adf303`, the `bound.inputs` of the record and the value in the line above. I rebuilt both from the bytes on disk.
- Its `reviewed` object is all zeros, as a proof with no gate entry must be; its only other bound object is its proof file, at the same hash.
- No other A6 proof reads `handoffs/KRQ-LEMMAS.md`, and none of their inputs digests moved: the new lemma's arrival cannot have changed another line (I checked all five, and each digest equals the one in the present gate).
- Lemma KR-Q assumes Lemma KR, whose own line is in this review; the record names it by statement id, and that statement is the one Lemma KR's record carries.

**The mathematics.** My KR-Q review (`2026-12-18-CLAUDE-SKEINREV-SKEINLAB-KRQ-REVIEW`) found the hand proof correct, read step by step against the checker, with one blocking change — a failed control must stop the look — which was made and is in the tree that ran. I repeat its two standing points here because the gate makes them live:

- The guards other than the agreement of the two constructions do not replace it. With the same balanced error put into both constructions, wrong ranks were accepted at t = 12, 14 and 16 (59 of 60, 25 of 131 and 18 of 279 faults tried). What makes the quotient right is that two constructions with separate proofs agree.
- Still open (PROPOSED, as before, and repeated in the KR-Q note): recompute the t = 20 quotient with code sharing nothing with those two constructions. It is the only cheap check that would catch a fault shared by both.

Neither point blocks the line: the lemma is what the gate reviews, and the lemma is correct.

## 5. Rule E2, the look-log offset

**Verdict: correct, and narrow enough to use. Its own controls leave three of its conjuncts unexercised; my twelve cover them, and all are refused.**

E2 lets the new look log differ from the old one by the two events the t = 20 look writes. `without_e2` accepts only if: exactly two events carry the look's split; they are adjacent; they are a `created` then a `look`; the creation's `spec.t` is 20; the look's `queries` is exactly the frozen conjecture's id; its `size` is 1; the whole log's `seq` is 1..n with no gap; and, after dropping the pair and taking 2 off every later `seq`, the result equals the old log event for event, queries included.

- **It is correct (SOURCE: `compare.txt`).** I implemented the rule again myself, from the text of `EXCEPTION.md`, and ran it on the real logs: the new log has 52 events against 50, and under the rule it is the old log exactly. The old log holds no event of that split, so the pair is an insertion and not a change.
- **The mapping matters, and it is sound.** The two logs are not equal event for event as bytes: 25 look events name claim ids that moved. The comparison maps old ids to new through the pairing of the claims, then compares. That mapping is earned, not assumed: with it, 16,934 paired claims agree in every other field (my own pairing and my own diff, `compare.txt`), so an id's new value is the same claim's. A reader should know that E2 is checked on mapped queries, and `EXCEPTION.md` would be clearer for saying so (PROPOSED, nit).
- **Every conjunct earns its place (SOURCE: `compare.txt`).** I built twelve damaged logs, each breaking one conjunct — a look of size 2; the look before its creation; the pair split apart; a third event of the look's split; the look's query dropped; another claim queried; an event far from the look changed; the later numbers left unshifted; a second look at t = 20; an event of another split added; the creation at another t; the look removed. Every one is refused, and the real log still passes. So no conjunct is dead and none of these twelve holes is open.
- **The author's nineteen controls (SOURCE: `exception_controls.py`, read).** All nineteen refuse, as reported. Three conjuncts are not exercised by them — the look's `size`, the created-before-look order, and the adjacency of the pair — and the harness strips `queries` from its cases, which makes it slightly weaker than the rule it tests. My twelve cover all three. PROPOSED: fold three of my cases into `exception_controls.py`, so the file tests every conjunct it claims.
- **Narrower is possible and not clearly better.** E1 pins its two claims by exact id; E2 pins its two events by shape. A maximally narrow E2 would pin the pair's bytes, `items_sha256` included. I do not ask for it: the shape is what makes the insertion acceptable, and a changed look cannot hide behind it, since run 2 was compared to run 1 file by file as well. Worth one sentence in `EXCEPTION.md` saying that this is the choice made (PROPOSED, nit).
- **E1, in passing (SOURCE: `compare.txt`).** The two set-aside claims are the conjecture and the computed result of the look, absent from the old results, with the recorded kind, reading, statement, t and rank. E1 applies and no wider.

## 6. README.md

**Verdict: accurate; one wording nit.** The file in the tree is the package's postimage byte for byte, and the only changes are the t = 20 paragraph and the line my D8-2 review's O4 named (SOURCE: `compare.txt`).

- Every number in the new paragraph is in the results I checked: rank 224,617,107, kernel 430,111,968, the controls at t = 14, 16 and 18, and "a second full run wrote the same `results/`, byte for byte" (525 files, name for name, and the tree now holds those bytes).
- The paragraph says the lemma and everything assuming it "read unknown until the lemma's own gate review has its line in `reviews/gate.json`". That is the right claim, and it stays true after this review lands: the line is what makes the reading yes.
- **O4 is done:** "use this one" is gone.
- **Nit N1.** Its replacement reads "the suite, pinned as a run is (card D8-2): 488 tests", which is garbled. PROPOSED, exact text: `    python run_tests.py                        # the suite, pinned as a run (card D8-2): 488 tests`. README is in no code version, so this costs nothing and needs no rerun.

## 7. The KR-Q note

**Verdict: sound; two nits.** `KRQ.md` in `2026-12-19-CLAUDE-MATH-SKEINLAB-KRQ-NOTE` (OB `cec317eeeaa0caef78de82678101fafe83f4d93cc3b1e9418ad3c1e838474317`, the file at `a576344adb492f8fcbb963b79c4862ed77a9f0ba22098f50650529805b3088ce`). I checked the three sentences its author asked about and every number in it against my own checks.

- Section 3's "This agreement matters most" states my finding correctly, if mildly: at t = 12 the other guards accepted 59 of the 60 balanced shared faults I tried. **Nit N2 (PROPOSED):** give that figure, so a reader sees how little the other guards cover.
- Section 2 on how blind the look was is right in what I can check: `handoffs/KRQ-PREDICTION.json` was committed in `986fabb`, the last commit before the look, and every later full run takes the look again at the same split. What the outside report printed I did not read in this round; the note's claim there is its own, and it is the careful one — it says the look was blind to any certificate result at t = 20, not to the theorem's value.
- Section 4's row on the old results is right in every part: 16,934 claims pair; the new claims number 11 — nine of KR-Q's two new types, plus the conjecture and the computed result of the look — and the two look-log events renumber the later ones. It states the difference as a fact and leaves the exception to this review, which is the right division.
- **Nit N3 (PROPOSED).** "Run 1, with the blind look ... 16,945 claims" and the table's last row read as though the suite and the runs were all of the evidence; the note's own sentence "The gate review and the full run after it came later than this table" covers it, but a line saying which run the repository's `results/` came from would save a reader the question.
- Nothing in the note claims a reading the gate does not give, and its "How to read it" paragraph says exactly the right thing.

## 8. Findings

- **N1** (README wording), **N2** (the note's figure), **N3** (the note's run table): nits, none blocking, none touching code.
- **P1** (PROPOSED): add three cases to `exception_controls.py` so every conjunct of E2 is exercised, and say in `EXCEPTION.md` that E2 is checked on mapped queries and why the pair is pinned by shape, not by bytes.
- **P2** (PROPOSED, standing from the KR-Q review): recompute the t = 20 quotient with independent code.

No finding blocks the fifteen lines.

## Not run

- Anything at t = 20, any full run, any run inside `C:\SkeinLab`, and the test suite.
- The author's scripts, as evidence. I read them; I ran my own.
- A fresh reading of the fourteen proofs' mathematics (section 2 says what stands in for it).
- The report text and the stages with no proof.
