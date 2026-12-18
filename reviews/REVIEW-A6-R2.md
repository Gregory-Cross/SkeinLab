# REVIEW-A6-R2: gate review of A6's four proofs and Lemma KR on SkeinLab 9a1d5b0 plus the A6-R4 tree

Verdict: **PASS WITH NITS** (0 blocking for the proofs). All five proofs are approved at the gate values below:
- the three factorisation lemmas;
- the perfect-code realisability proof;
- Lemma KR, new in A6-R4.

I recomputed each value with my own finite check, never with the author's scripts, `run_all.py` or the test suite. One landing finding, **F1**, is not about the proofs: when the writer enters these five ids in `reviews/gate.json`, two tests will fail as written (section 6). Fix them with the landing.

Reviewer: Claude SkeinRev (card 0002 from Claude A). I wrote no part of S1, A6, A6-R4 or B1.

Labels: SOURCE = read in a file, in `git` output, or in my checks' output; INFERENCE = my reasoning; PROPOSED = a suggestion.

## Gate lines

gate: A6:lemma:factorisation:hamiltonian-cycles code_version 3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:lemma:krylov-rank code_version 3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166 inputs 12ad43e99fe3a14320bf585396de98b9e6e5358517639736c8b15dd06132221e
gate: A6:lemma:factorisation:maximal-independent-sets code_version 3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:lemma:factorisation:perfect-codes code_version 3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166 inputs f948e532e841823d59e278c8fdd844c0e3d4724dcc8dc32425bbf0153b89b2f7
gate: A6:proof:realisability:perfect-codes:every-k code_version 3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166 inputs 35a4fdb3966c30a1c25bd063c6de1dd8acead3cfd4dca7640b525b59b0d42e54

For `reviews/gate.json` (PROPOSED, the form `stagekit.gate_index` requires):
- Add the five ids under `"proofs"`, each as `{"code_version": <value above>, "inputs": <value above>, "review": "reviews/REVIEW-A6-R2.md"}`.
- Add `"reviews/REVIEW-A6-R2.md": <this file's SHA-256 as copied>` under `"reviews"`.
- Keep the nine B1 entries and REVIEW-B1-R2 as they are.

Copy this file byte for byte: `gate_entry` hashes the bytes and looks for each gate line as a line of its own.

## Words

- **Track A code version.** `run_all.stage_version(name)` for a stage outside `TRACK_B_CODE` is `stagekit.named_version(util.code_version(ROOT))`. That is the SHA-256 of the canonical JSON of `{"files": D, "interpreter": stagekit.interpreter()}`, using the interpreter of the run_all process.
  - **D**, the files digest, is `util._files_digest` over `run_all.py` and then each `skeinlab/*.py` in `sorted(os.listdir)` order: 31 files here.
  - Each file contributes its relative path, a NUL byte, its bytes with CRLF read as LF, and another NUL.
- **inputs.** The SHA-256 of the canonical JSON of `inputs_map(out, stage_reads(ctx))`, taken by `stagekit.gate_bound` when the proof is written. That is {path relative to the repository: SHA-256 of the bytes read} over the stage's data reads so far.
  - Reads inside the output folder are left out.
  - The gate reader's own reads (`reviews/gate.json` and the review files it names) are logged apart and are never in this key.
- **H_t, Krylov certificate, Lemma KR.** As `handoffs/A6-R4-LEMMAS.md` defines them.

## 1. The gate values, recomputed (SOURCE: checks c1 and c2)

- **Files.** My own script, `c2_gate_values.py`, imports no SkeinLab code. It hashes `run_all.py` and the 30 package files in `util.code_version`'s order. No file holds CRLF.
- **Files digest** = `191c49bf3f986dabfad7c57ad0faa4104164a13be5252de911ba533dae319129`.
- **Interpreter.** I started the interpreter that `results/stages.json` names, pinned: `PYTHONHASHSEED=0` and no other `PYTHON*` variable. Its identity equals the record of every stage from A1-A2 to B1, field by field (`3.14.8 (tags/v3.14.8:8e6e75d, Sep 30 2026, 18:19:33) [MSC v.1944 64 bit (AMD64)]`, `c:\python314\python.exe`, hash seed 0, optimisation 0, utf8_mode 0).
- **code_version** = `3d7303fbca07e01d6f07fa3e4cb23282d6d0d7936cd988e692c81ee19980e166`. It equals all of these:
  - the `code_version` of stages A1-A2, A3, A4, A5, A6a, A6b and A6c in `stages.json`;
  - `bound.code_version` and `evidence.code_version` of all five records;
  - the five lines in A6-R4.md section 5.
- **inputs**, each the SHA-256 of a read map I built from the bytes on disk:
  - `{"handoffs/A6.md": 1d82279c…}` → `f948e532…`, for the three factorisation lemmas;
  - `{"handoffs/A6-R1.md": e0070b7b…, "handoffs/A6.md": 1d82279c…}` → `35a4fdb3…`, for realisability;
  - `{"handoffs/A6-R4-LEMMAS.md": 6105626f…, "handoffs/A6.md": 1d82279c…}` → `12ad43e9…`, for Lemma KR.

  Each value equals the record's `bound.inputs` and the line in A6-R4.md section 5. Each record's `reads.inputs` is exactly that map.
- **The five records** (`results/claims.jsonl`, lines 1394, 1485, 1651, 1895 and 1896):
  - In the four A6 proofs, the bound and reviewed objects differ only in `code_version` and `inputs`. Their reviewed values are all zeros, since there is no gate entry yet. Each proof's own objects equal what was reviewed: its proof file, its `definitions:` digest and its `source:` digest.
  - `proof_files` is `["handoffs/A6.md"]` for the lemmas and `["handoffs/A6-R1.md"]` for realisability.
  - `reads.gate` is `{"reviews/gate.json": d21b1c78…}`, the present B1-only gate. `gate_review` is empty.
  - `review_sha256` names REVIEW-A6 `b1e7f207…` and REVIEW-A6-R1 `0d8c1e57…`, the SHA-256 of those files as I hashed them in the coordinator's review folder.
  - Each of the four gives unknown, with the stop "re-review: the stage's code_version and inputs differ…".
  - Lemma KR is stored as a conjecture, with bound objects `{code_version, inputs, handoffs/A6-R4-LEMMAS.md: 6105626f…}`, proof file `["handoffs/A6-R4-LEMMAS.md"]`, and the stop "awaits its independent review".

## 2. The inputs (SOURCE: c1, c2; `run_all.a6_lemma`, `a6_realisability_proof`, `krylov_lemma`)

- **The files.** I opened every file in the five read records and hashed it:
  - `handoffs/A6.md`: `1d82279cce4b35d4808804b9c370a13aa3461449e2bbc7a820ace38d49439010`;
  - `handoffs/A6-R1.md`: `e0070b7b7b9f8bf373a2c5992a2362909d1b3030a874e23ad0bf92c68aef5253`;
  - `handoffs/A6-R4-LEMMAS.md`: `6105626f91ce1ed29fab4c4da79f046133e6c140901a217f5404e0456d60b80f`.
- **Nothing else is read before a proof.** Each stage's whole-stage input record in `stages.json` is the proof map plus `reviews/gate.json`, and, in A6a and A6c, a file read later in the same stage:
  - A6a: {A6-R4-LEMMAS.md, A6.md, reviews/gate.json};
  - A6b: {A6.md, reviews/gate.json};
  - A6c: {A6-R1.md, A6.md, reviews/gate.json}.

  A1-A2 to A5 record no inputs, so the run made no reads at import time or at startup.
- **The gate file.** `reviews/gate.json` is an input of each stage, checked on reuse (REVIEW-B1-R2 N1). It is in no proof's inputs key, because `gate_bound` hashes `stage_reads` and the gate reader logs apart. That is the design (card S1-R6): a review cannot name itself. So the gate's landing adds nothing to any inputs key.
- **Lemma KR's key is wider than the card's premise** (N1 below). It holds `handoffs/A6.md` as well as the lemma file, because stage A6a reads A6.md first, for the Hamiltonian-cycle lemma, and `gate_bound` hashes every read so far.

## 3. The code delta, `3f42c1a` to the snapshot tree, over Track A's code

**What changed** (SOURCE: `git diff --stat 3f42c1a -- skeinlab run_all.py`, `git diff --quiet`, check c5).
- `skeinlab/states.py` is byte-identical: SHA-256 `9a230ce3…`, the bytes the reviewed source digests were taken on. So are `graphs.py`, `tsp.py`, `handoffs/A6.md` and `handoffs/A6-R1.md`.
- Changed: run_all.py, `__init__`, census, claims, holdout, report, status, util. New: dispatchwalk, lp, stage_b1, stagekit, stagerun, trackb, tspbounds, tspcheck, tspexact, tspinst, and, untracked, krylov and krylov_check.

**The question.** Could anything outside the bound definitions change what the proofs' probes and checks compute?

**Answer: no** (INFERENCE from the SOURCE below).
- **The bound objects match.** The three factorisation lemmas bind `source:<target>` and `definitions:<target>:k<=4`. The realisability proof binds `source:perfect-code-gadgets` and `definitions:perfect-code-gadgets:k<=4`.
  - All of these equal the reviewed values, and `run_all`'s reviewed constants (`A6_REVIEWED_*`, `A6_REVIEW_FILES`) are unchanged since `3f42c1a`.
  - The definitions digests are values on a probe: states, W and a-vectors on every census piece with at most 4 vertices, for k ≤ 4. Since they are equal, the definitions returned the reviewed values on the probe (barring a SHA-256 collision).
- **The proof functions' delta is gate plumbing only** (c5, comparing unparsed sources).
  - `a6_lemma` and `a6_realisability_proof`: `os.path.exists` becomes the recorded `util.exists`; `gate_bound` wraps the bound objects; `proof_evidence` gains the proof id and `files=`.
  - `definitions_digest` and `gadgets_digest`: each root is called through `stagekit.probe_call`, which checks the sorts of its arguments and returns `f(*args)`.
  - `gadget_sources`: `getattr(ST, n)` becomes the attributes `ST.pc_gadget_piece` and `ST.pc_witnesses`, the same objects.
  - `definition_sources`, `tagged`, `make_claim`, `validate_claim` and `statement_id` are unchanged.
- **census.py.** `enumerate_census` changes only for k = 0, a new branch for B1. The k ≥ 1 path the probe uses is unchanged.
- **No patching across modules.** Track A runs `run_all.py` and every package module in one process, so check c3 scanned all 31 files. It listed:
  - every attribute write or deletion not on `self`;
  - every `setattr` or `delattr`;
  - every `global` or `nonlocal`;
  - every rebinding of an imported name;
  - every in-place mutation reached through an imported name.

  The whole list is:
  - the loader (`sys.meta_path`, `spec.has_location`);
  - `sys.pycache_prefix` and `sys.path.insert(0, ROOT)` in the dispatcher's start-up;
  - the context fields (`ctx.version`, `ctx.store`, `ctx.read_mark`, `ctx.startup_reads`, `ctx.opens_mark`, `ctx.gate_mark`);
  - `os.remove` of output or lock files;
  - local variables named `S` or `A` inside functions (`stirling2`, the A3 search loop, `a6_exact`). These shadow the module aliases locally and write nothing to a module.

  None touches `states`, `graphs`, `tsp`, `krylov_check` or an object they use.
- **The loader, util and the claims store.** These read as in REVIEW-B1-R2 section 4: the source is compiled from the snapshot bytes, the audit hook only records, and the store can only refuse. Codex Q's S1-R13 recheck covers the checker side, so I did not repeat it.

## 4. The proof text (SOURCE: c3)

- `handoffs/A6.md` is `1d82279c…`, which equals `run_all.A6_REVIEWED_PROOF_SHA256`, and REVIEW-A6 quotes it.
- `handoffs/A6-R1.md` is `e0070b7b…`, which equals `A6_REVIEWED_REALISABILITY_SHA256`, and REVIEW-A6-R1 quotes it.
- REVIEW-A6 (`b1e7f207…`) and REVIEW-A6-R1 (`0d8c1e57…`) equal `A6_REVIEW_FILES`.
- Neither file is edited. Each erratum's anchor occurs exactly once (A6.md line 94; A6-R1.md line 45), and neither inserted sentence occurs.

**Erratum item 3** (A6.md, A6c "States and W"; INFERENCE).
- *The step.* The state records, for a boundary vertex v ∉ P, only σ(v) ∈ {0, int, u}: at most one S-neighbour inside G1. So partial structures in which such a v has two or more S-neighbours inside G1 are dropped. Line 95 justifies the drop only for interior vertices and for vertices of P.
- *The sentence.* "N_{G1}(v) ⊆ N_G(v), so a vertex with two S-neighbours inside G1 has at least two in G." This closes the step:
  - gluing keeps every edge of G1 and maps G1's vertices injectively into G, so two distinct S-neighbours in G1 stay distinct in G's underlying simple graph;
  - N[v] then meets S at least twice, so no perfect code of G restricts to such a structure, and dropping it loses no code.
- It changes no state, no W, and no claim.

**Erratum item 4** (A6-R1.md, the gadget step; INFERENCE).
- *The step.* "Restricted to one gadget, the structure is one that the gadget alone (as a 1-boundaried piece) counts" needs two facts:
  - the interior conditions, which line 44 covers;
  - v's own condition holding inside the gadget.
- *The sentence.* "v's condition in the whole piece (no S-neighbour if v ∈ P, at most one otherwise) implies the same condition inside the gadget." This holds because v's neighbourhood in the gadget is a subset of its neighbourhood in the piece, and both conditions are closed under taking a subset.
- It closes the step and changes no claim.
- *Not checked:* the referee report itself (`perfect-code-rank-referee.md`) was not among my bound inputs. I judged each sentence against the step that A6-R4.md section 4 says it closes.

## 5. Lemma KR (SOURCE: `handoffs/A6-R4-LEMMAS.md`, `skeinlab/krylov_check.py`; check c4)

**The hand proof is sound** (INFERENCE, step by step).
1. *P_g commutes with H.* H[g(i), g(j)] = H[i, j] is equivalent to H P_g = P_g H, so H q(H) e_i = P_g H q(H) e_{i0} = 0 with g(i0) = i.
2. *P is idempotent with range ker H.* q(x)² − q(0) q(x) = x q(x) s(x) gives q(H)² = q(0) q(H), so P = q(H)/q(0) is idempotent. HP = 0, and Hv = 0 implies Pv = v.
3. *dim ker H = trace P.* Over ℚ an idempotent's trace is its rank.
4. *trace q(H) = N · u[i0].* P_g commutes with q(H), so the diagonal of q(H) is constant on orbits. Transitivity makes it constant, so trace q(H) = N · u[i0].

The conclusion dim ker H = N · u[i0] / q(0) follows. The corollary for H_t is also sound:
- relabellings preserve the number of cycles of p + q;
- the pair-by-pair σ is a bijection of the points, so the group is transitive;
- so the partner count is constant.

**The checker establishes the hypotheses.** It imports only `array` (c3), so no proposer.
- **S** fixes exact sorts.
- **M** fixes the list as the whole index set. Matchings are partner tuples, a canonical form, so `set` distinctness is real distinctness. `is_matching` tests fixed-point-free involutions, and the count is (t−1)!!.
- **C1, C2 and C3, with the constant partner count, make row i exactly {j : H_t[i, j] = 1}.**
  - `one_cycle` terminates, because M is checked before C2 and C3.
  - It is correct: the cycle through 0 has 2n points, and it is the whole cycle exactly when 2n = t.
- **K multiplies by those same slices.** Horner gives u = Σ q_j H^j e_0, with `q[0]` = q(0).
- Odd `starts`, negative ones included, cannot help a false certificate. C1 and K read the same slice expressions, so whatever a row is, it is validated as exactly the partner set.
- The two guards that only an arithmetic patch can reach (divisibility, and the kernel range) are implied by Lemma KR, as the author says.

**The probe at t = 2, 4 and 6, by my own code** (c4, no SkeinLab import).
- I built the matchings, H_t by brute-force cycle counting, its rank by exact Fraction elimination, and the minimal polynomial of e_0 by Krylov elimination on the full vectors (not on coset types), scaled to coprime integers with a positive leading coefficient.
- I checked the symmetry hypothesis directly for t ≤ 6: every relabelling preserves H, and the orbit of the first matching is all matchings.
- I formed the result dict the checker documents. The SHA-256 of its canonical JSON over t = 2, 4, 6 is `a7ad596b99a0c6202a4006fa5eac582c44497d0b05832b8431d1376b91f6c93a`, equal to the stored hint `probe:krylov-rank-checker`.
- At t = 2, 4, 6 and 8 the lemma's formula equals N − rank by elimination (all full rank).
- The stored t = 12 result (`results/a6a/matchings-rank-t12.json`) has 10,395 · 8015439766487040 / 180347394745958400 = 462 exactly, rank 9,933, `refused` null.
- I did not recompute the hint `source:krylov-rank-checker` (`e5a48cd4…`). It is outside the bound objects, and the code version binds the checker's bytes.

**The gating design (A6-R4 section 7) is sound** (INFERENCE from `stagekit.proof_evidence`, `gate_entry`, `proof_record_refusal`, `run_all.krylov_lemma`).
- **What the review binds.** `reviewed[lemma file]` is the SHA-256 read now, so that one comparison is tautological; the real binding is the inputs key, as the author argues.
  - `proof_record_refusal` requires `reads.inputs[lemma file]` to equal the bound SHA-256.
  - It requires the SHA-256 of `reads.inputs` to equal `bound.inputs`.
  - So a review that quotes `inputs 12ad43e9…` has bound the lemma bytes `6105626f…` (and A6.md).
- **How it reads.** The lemma reads yes only as kind `proof`, with `gate_review` set (a review file present, its SHA-256 matching, and the line quoted) and bound equal to reviewed.
  - An entry with other values gives a proof that reads unknown.
  - No entry, or a damaged gate, gives a conjecture that reads unknown.
  - No path reaches yes without a matching review.
- **What the code version covers.** It hashes all of Track A, so it binds the checker, the wiring in `krylov_lemma`, and the computed statement's text. Any code edit re-gates the lemma, which is conservative.

## 6. Test edits (A6-R4 section 7a, items 4, 5 and 8; SOURCE: `git diff -- tests`, `tests/test_a6r4.py`)

- **Item 4, `test_r1`.** It leaves out of its fresh-look count only the look whose queries include the `a6-matchings-rank-prediction` conjecture, and it still asserts exactly 4 fresh-piece looks. Not weakened.
- **Item 5, `gate_stand_in.py`.** A proof id the stand-in is not given now reads the real `reviews/gate.json`, through the saved `stagekit.gate_entry`. It hides no failure: an id that is given still takes the stand-in's values, and the real gate is read, never forged. But see F1.
- **Item 5, `test_s1`.** It now asserts B1's exact input map: the lemma file, the gate file's SHA-256 (or absent), and each review file the gate names for B1. Still equality, so still strict.
- **Item 5, `test_s1r6`.** The fixture now copies `reviews/`.
  - INFERENCE: its first run's B1 proofs then read yes on the real REVIEW-B1-R2, since the copy has byte-identical code and inputs. So the copied first-run tree that the fixture keeps (`cls.unreviewed`) is no longer unreviewed for B1. The comment was adjusted to say so.
  - Its only user, `test_the_last_check_reads_the_tree_whole`, tests `final_check`'s structure, which does not depend on the proofs' readings. Not weakened.
- **Item 5, `test_b1`.** The stop assertion was loosened, from "re-review: the stage's code_version and inputs differ" to the prefix "re-review: the stage's code_version ". See N3.
- **Item 8, `test_a6r4.Route`.** It adds the refusals for t not even, uncovered rows, C3 (by a patched `partner_count`, restored in `finally`) and an empty q, beside a passing control. It also tightens the three K assertions to the exact refusal. This adds coverage and weakens nothing.

## 7. Findings

**F1 (landing; not about the proofs, so it blocks no gate line). Once A6's entries land, two tests fail.**
- *The mechanism* (SOURCE, then INFERENCE).
  - `gate_stand_in.reviewed({})` now falls back to the real gate for ids it is not given.
  - `run_all.krylov_lemma` stores the lemma as kind `proof` whenever `gate_entry` returns a review (`if ev["gate_review"]`), whether or not the values match.
  - After the writer adds REVIEW-A6-R2 and the five entries:
    - `test_a6r4.Claims.setUpClass` runs `a6_matchings_rank_test` under `reviewed({})` with `ctx.version = code_version(run_all.ROOT)`, an unnamed digest;
    - the real entry for `A6:lemma:krylov-rank` is found and its review is valid, so the lemma is stored as kind `proof`, giving unknown;
    - `test_the_lemma_is_gated` asserts `lem["kind"] == "conjecture"` and "awaits its independent review".
- *Concrete case.* Land the gate, then run `python -m unittest tests.test_a6r4`: `test_the_lemma_is_gated` fails at line 190.
- *The second test.* Likewise `test_a6.Stages.test_until_a_review_reads_the_gate_the_proofs_read_re_review` (lines 383-391). Its "shipped" first run, under `reviewed({})`, now sees the real A6 entries:
  - Lemma KR becomes a `proof`, where the test asserts `("conjecture", "unknown")`;
  - the four A6 proofs either read yes or carry a stop other than "code_version and inputs differ", depending on whether the test process's code version and inputs equal the reviewed ones. Either way the assertion fails.
- *Also check after landing* (INFERENCE, not certain): `test_s1r5`'s revocation blocks, which use `reviewed({})` for A6c's proofs and will now see real entries, and `test_s1r6.test_q_table`'s counts.
- *Fix (PROPOSED).* Give the stand-in an explicit "absent" mode, so a test that means "no entry" gets none: for example `reviewed(values, absent_prefixes=("A6:",))`, or have `reviewed({})` used for the shipped state hide the ids of the stage under test. Then run `tests.test_a6`, `tests.test_a6r4`, `tests.test_s1r5` and `tests.test_s1r6` once after the gate lands, before the commit.
- *Keep the fix under `tests/`.* `util.code_version` hashes only `run_all.py` and `skeinlab/*.py`, so a test-only fix keeps the five gate lines valid. A fix in either of those would move the code version and void them.
- *Why now.* This is the A6-R4 lesson ("landing the first real input that tests had only seen absent…") one landing later. It is the A6 entries, not B1's, that the A6 tests had only seen absent.

**N1 (nit, a premise of the card; SOURCE).**
- *The premise.* The card says Lemma KR's inputs key is "the lemma file".
- *What the record shows.* It is `{handoffs/A6-R4-LEMMAS.md, handoffs/A6.md}` (`12ad43e9…`), because A6a reads A6.md first.
- *Effect.* This is correct by the gate's definition and harmless. It over-binds: an edit to A6.md, for example applying errata 3 or 4 in place, would also make Lemma KR read unknown until re-reviewed.
- *PROPOSED.* Nothing now. If A6 ever moves into its own interpreter (A6-R4 section 6, idea 3), the lemma's key would narrow.

**N2 (nit, a premise of the card; SOURCE).**
- *The premise.* The card's Words line defines the code version through `util.stage_code_version`.
- *What the source shows.* For Track A it is `util.code_version`: `run_all.py` and all 30 package files, with the run_all process's interpreter (`run_all.stage_version`). `stage_code_version` (a module closure, pinned interpreter) applies to Track B only. I recomputed by the Track A definition.

**N3 (nit, a test that could hide a regression; SOURCE `tests/test_b1.py` line 551).**
- *The loosening.* The prefix "re-review: the stage's code_version " accepts both "code_version differ" and "code_version and inputs differ". So a regression in which the in-process B1 inputs also stopped matching would pass.
- *PROPOSED.* Assert the exact stop the docstring describes, that only the code version differs. This is the author's own new idea 2 ("assert a refusal's exact message").

## 8. B1 holds (card item 7; SOURCE: c2)

- B1's closure is still the 19 files, and its files digest is still `9cba2eca…`.
- Its code version is still `5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2`, by my recomputation and in `stages.json`.
- A6-R4 changes none of the 19 files: krylov and krylov_check are imported only by `run_all.py` (c3).
- *Landing note* (INFERENCE). Writing the new `reviews/gate.json` changes a gate read of B1's stored proofs, and of A6a to A6c. So the stored B1 claims read stale on a live `--check` until rerun, and reuse refuses from A6a on. The full run the author plans covers both.

## 9. Checks run (my own, each under `run_capped.py --mb 1024`, one at a time, reading SkeinLab read-only)

| check | what | result |
|---|---|---|
| c0_snapshot.py | the 23 snapshot paths against SNAPSHOT.json and the snapshot's tree copies; `git status` paths equal to SNAPSHOT.json's | 23 of 23 OK, sets equal, exit 0 (run at the start and again before sealing) |
| c1_extract.py, c1b_show.py | stream the claim stores for records with a proof_id; print the gate fields and the stage records | 5 A6 records (4 proofs, 1 conjecture), 9 B1 proofs, exit 0 |
| c2_gate_values.py | Track A files digest, the live pinned interpreter, code_version, the five inputs, compared with records, stages.json and A6-R4.md; B1's closure and version | all match, exit 0 |
| c3_text_and_writes.py | proof-file and review-file SHA-256 against the constants; erratum anchors; mutation scan over 31 files; the checker's imports | (a), (b) and (d) hold; 31 benign listings (section 3); exit 0 |
| c4_krylov_probe.py | independent H_t, rank, minimal polynomial, Lemma KR's formula, the symmetry check, the probe digest, t = 12 arithmetic | probe digest equals the hint, all hold, exit 0 |
| c5_function_delta.py | the A6 proof functions and constants, `3f42c1a` against now (read-only `git cat-file`) | gate plumbing only; reviewed constants unchanged |

Read-only `git -C C:\SkeinLab` commands: `rev-parse`, `status --porcelain`, `log`, `show --stat 3f42c1a`, `diff --stat 3f42c1a -- skeinlab run_all.py`, `diff --quiet 3f42c1a` over the proof files, states, graphs and tsp (exit 0), `diff 3f42c1a` over census and status, `diff -- tests`, and `cat-file -p 3f42c1a:<file>`.

**NOT RUN:**
- the test suite, `run_all.py`, `--check` and the author's scripts. The card forbids them, so F1 is INFERENCE from source, not an observed failure.
- the KR checker itself. I reproduced its documented outputs independently instead.
- the hint `source:krylov-rank-checker`.
- the referee report's text (not a bound input).
- Codex Q's checker-side review of S1 to S1-R13 (the card says not to repeat it).
- a re-proof of the A6 lemmas, which section 3 shows is not needed.
