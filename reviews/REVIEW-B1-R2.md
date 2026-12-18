# REVIEW-B1-R2: gate review of the nine B1 lemma proofs on SkeinLab 9a1d5b0

Verdict: **PASS WITH NITS** (0 blocking). All nine B1 proofs are approved at the gate values below. I recomputed each value with my own finite check, never with the author's scripts or `run_all.py`. The two nits concern the rerun plan and A6-R4, not the proofs.

Reviewer: Claude SkeinRev (card 0001 from Claude A). I wrote no part of S1, A6 or B1.

Labels: SOURCE = read in a file, in `git` output, or in my checks' output; INFERENCE = my reasoning; PROPOSED = a suggestion.

## Gate lines

gate: B1:L1 code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L2 code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L2a code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3a code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3b code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L3c code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L4 code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L5 code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62
gate: B1:L6 code_version 5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2 inputs 5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62

For `reviews/gate.json` (PROPOSED form, following `stagekit.gate_index`): each of the nine proof ids maps to `{"code_version": <the value above>, "inputs": <the value above>, "review": "reviews/REVIEW-B1-R2.md"}`, and `"reviews"` maps `"reviews/REVIEW-B1-R2.md"` to this file's SHA-256 as copied. Copy this file byte for byte. `gate_entry` hashes the bytes and looks for each gate line as a line of its own.

## Words

- **closure**: the set of package files `util.module_closure` reaches from B1's worker module, `skeinlab/stage_b1.py`, by static imports, plus `skeinlab/__init__.py`.
- **files digest**: SHA-256 over the closure's files in sorted order. Each file contributes its relative path, a NUL byte, its bytes with CRLF read as LF, and another NUL (`util._files_digest`).
- **code version**: the SHA-256 of the canonical JSON of `{"files": files digest, "interpreter": interpreter identity}` (`stagekit.named_version`). The interpreter identity is `stagekit.interpreter()` as the pinned worker reports it.
- **inputs**: the SHA-256 of the canonical JSON of the map {path relative to the repository: SHA-256 of the bytes read} over the stage's data reads before the proof key is taken (`stagekit.gate_bound`, `inputs_map`). Reads inside the output folder are not counted, and neither are the gate reader's own reads.

## 1. The gate values, recomputed (SOURCE: checks c2 and c5)

- **Closure.** My own static-import walker, `c2_gate_values.py`, imports no SkeinLab code and reaches exactly the 19 files the scope draft lists: __init__, canon, census, claims, graphs, holdout, identities, linalg_check, lp, scaling, stage_b1, stagekit, stagerun, trackb, tspbounds, tspcheck, tspexact, tspinst, util.
- **Files digest** over those bytes on disk: `9cba2eca96ef4b13a70a3cc94351ccaeacd9cf4ea450041c1175887bfe85c471`.
- **Interpreter identity.** I started the interpreter that `results/stages.json` names, the way the worker is started: `-B -s -S`, `PYTHONHASHSEED=0`, and no other `PYTHON*` variable. Its identity equals the stored record field by field (`3.14.8 (tags/v3.14.8:8e6e75d, Sep 30 2026, 18:19:33) [MSC v.1944 64 bit (AMD64)]`).
- **code_version** = `5a1423f1ff572525eacba4dfa6fd11a1b159a248554066434d985c80a4d438c2`. It equals the stored `bound.code_version` and `evidence.code_version` of all nine claims in `results/claims/B1.jsonl`, lines 1 to 9, and B1's manifest entry in `results/stages.json`.
- **inputs** = SHA-256 of `{"handoffs/B1-LEMMAS.md":"8117e55530ac134c067aaead4e870bbc17fe5c70f6ba241df6d6a3bf1b2caac8"}` = `5ef1baf2ecfefacac0b9d3c8f8e52e3cbe338aaa3e1da4c84a3066bd0524da62`. It equals the stored `bound.inputs` of all nine claims. In each claim, `reads.inputs` is exactly that one-entry map.
- **Bound objects** (check c5). In each of the nine claims, the bound and reviewed objects differ only in `code_version` and `inputs`; the reviewed values of those two are all zeros, because no gate entry exists yet. The proof's own objects, `source:<lemma>`, `probe:<lemma>`, the lemma file and the lemma file with the delta undone, are equal to what was reviewed. `proof_files` is `["handoffs/B1-LEMMAS.md"]`. The gate read is `{"reviews/gate.json": "absent"}`. `review_sha256` names REVIEW-B1 `783819ba6b3e38c0abc267febc9175411a8b31d102df22ba305bb93a899c8268` and REVIEW-B1-R1 `e0b64f106140b930010a85a3164bb8bef43c204548fcfd60b457e612f90c4467`, the SHA-256 of those files as I hashed them. Each claim gives unknown, with the stop "re-review: the stage's code_version and inputs differ…".

## 2. The inputs (SOURCE: checks c2 and c3; `trackb.run_b1` and `write_lemmas`)

- The read record names one data file, `handoffs/B1-LEMMAS.md`. I opened it and its SHA-256 is `8117e55530ac134c067aaead4e870bbc17fe5c70f6ba241df6d6a3bf1b2caac8`.
- Nothing else is read before the proofs:
  - `run_b1`'s first act is `write_lemmas`.
  - Its one data read is `lemma_file_bindings` (`util.exists`, then `util.read_bytes`).
  - `source_digest` reads code from the loader's snapshot, not through `read_bytes`.
  - `proof_evidence` reads only through the gate reader.
  - The probes are built in code (`probe_instances` uses the constant `PROBE_SALT`, never `ctx.config`).
- B1's whole-stage input record in `stages.json` agrees: `handoffs/B1-LEMMAS.md` and `reviews/gate.json` (absent) only. So the worker made no reads at import time or at startup.
- The inputs key is exactly `{handoffs/B1-LEMMAS.md}`. `reviews/` does not exist in SkeinLab now.

## 3. The proof text (SOURCE: check c3)

- `handoffs/B1-LEMMAS.md` is `8117e55530ac134c067aaead4e870bbc17fe5c70f6ba241df6d6a3bf1b2caac8`. That is the "Now" value B1-R1 gives, and the value REVIEW-B1-R1 quotes; my check found the string in that file.
- B1-R1's new text, "accepts g only if both of these hold:", occurs exactly once, and the old text does not occur.
- Undoing the delta gives `d1b3e9178fe8c5db2b8a90701f98ca398e1975080806840e9c08ff01c4770b3b`. That is the SHA-256 B1-R1 gives for the bytes REVIEW-B1 read, and REVIEW-B1 quotes it.

## 4. The code delta, `2ef661d` to `9a1d5b0`, over B1's closure

**What changed** (SOURCE: `git diff --stat` and `git diff --quiet`).
- 11 of the 19 files are byte-identical: canon, census, graphs, identities, linalg_check, lp, scaling, tspbounds, tspcheck, tspexact and tspinst.
- Check c3 also matched `tspcheck.py`, `tspexact.py`, `tspinst.py`, `tspbounds.py` and `lp.py` to the SHA-256 values B1-R1 lists.
- 8 files changed: `__init__`, claims, holdout, trackb, util, and the new stage_b1, stagekit and stagerun.

**The question.** Could anything outside the bound definitions change what the lemmas' probes, certificates and exact rational checks compute?

**Answer: no** (INFERENCE from the SOURCE below). Everything the S1 delta added can refuse a run or decide yes or unknown. None of it can feed a different value into a checker or change a checker's code.

- **Checkers.** All nine lemmas rely only on functions of `tspcheck` and `tspexact` (`trackb.LEMMA_ROOTS`; the lemma file's "Checker" lines). Both files are byte-identical to REVIEW-B1's.
  - Each `source:` digest equals the value reviewed before S1. That digest covers each root and everything it reads.
  - The S1 diff leaves `trackb._REVIEWED_DIGESTS` untouched.
  - S1 changed `source_digest`'s algorithm, adding parts such as `name:` and `classes:`. The digests are still equal, so none of those parts arose for these roots (INFERENCE: barring a SHA-256 collision).
- **trackb's delta** (SOURCE: the full diff). It touches only these places:
  - the imports;
  - the `REVIEW` text and `REVIEW_FILES`, which add REVIEW-B1-R1;
  - `ROOT_REFS`, static lambdas that return the same function objects that `getattr` returned before;
  - `lemma_roots`;
  - `probe_values`, where each checker call is wrapped in `stagekit.probe_call`, which checks the sorts of the arguments and then returns `f(*args)` unchanged;
  - `lemma_file_bindings`, which now goes through `util.exists` and `util.read_bytes` and reads the same bytes;
  - `write_lemmas`, which calls `gate_bound` and passes the new arguments of `proof_evidence`;
  - the module docstring.

  No line of the census, certificate, label-table, OPT or L6-piece code changed. The `probe:` digests equal the reviewed ones, so the checkers gave the same values on the probe.
- **Loader** (`skeinlab/__init__.py`, new). It runs each module as `compile(snapshot bytes, origin, "exec", dont_inherit=True)` with the default optimisation level, then `exec` into the module's own dict. INFERENCE: this is what CPython's source loader does (`source_to_code`). The module's builtins are the interpreter's own. The pinned worker runs with optimisation 0, so `assert` statements stay, and with hash seed 0.
- **util.** The audit hook only records: it catches every exception and never raises. `read_bytes`, `exists` and `read_lines` return what `open` returns. The util diff removes only I/O lines: the old `write_text`, `file_sha256` and `code_version` file reads. `canonical_json`, `check_no_floats`, `loads_strict`, `sha256_hex`, `sha256_of_obj` and `qdiv` read as before, and the unchanged probe digests confirm the serialisation.
- **claims and holdout.** Their file access now goes through util. `Store` also loads the prior store files and refuses duplicate ids, which can only raise. No checker reads the store.
- **stagekit, stagerun and the worker.** These hold the evidence, gating, interpreter and closure checks. Each of them refuses, or sets gives and stop; none passes a value to a checker. The worker hands the stage only the request strings and stagekit objects.
- **No patching from inside the closure** (SOURCE: checks c3 and c4, over all 19 files). I listed every attribute write or deletion not on `self`, every `setattr` or `delattr`, every `global` or `nonlocal`, every rebinding of an imported name, and every in-place mutation reached through an imported name (subscript stores, mutating method calls, augmented assignment). The whole list:
  - `spec.has_location` (the loader's own spec object);
  - `ctx.read_mark` and `ctx.startup_reads` (the worker's context);
  - `sys.meta_path[:]` and `sys.meta_path.insert` (installing the loader);
  - `os.remove(path)` (a store file, listed only because it shares a name with a list method).

  None of these touches an object a checker uses.

I did not re-prove the lemmas. The delta touches nothing they rely on, and the card allows that in this case.

## 5. Findings

**N1 (nit, a premise of the scope draft; SOURCE, then INFERENCE).**
- *The premise.* Section 2 of the scope draft says: "Reuse keys do not include the gate reader's reads, so a stage whose code and inputs are unchanged may reuse its stored unknown." That is not so.
- *What the source shows.*
  - `stagerun.run` records `inputs_map(out, all_stage_reads(ctx))`, which includes the gate reader's reads.
  - `results/stages.json` lists `reviews/gate.json: absent` among the inputs of A6a, A6b, A6c and B1.
  - `run_all._verified` refuses to reuse a stage whose recorded input changed: "stage … read reviews/gate.json, which has changed since the run that wrote it …; rerun it".
- *Concrete case.* The writer adds `reviews/gate.json` and this file, then runs `python run_all.py --stage B1`. `--stage B1` reuses the A1 to A6c prefix, and `check_reuse` on that prefix refuses at A6a, so the run exits 2 (REFUSED) before B1 runs.
- *Effect.* No stale unknown can be reused, which is safe.
- *Fix (PROPOSED).* Rerun with `--stage A6a`, which reuses A1 to A5 (they record no gate read) and reruns A6a, A6b, A6c and B1, or run the full pipeline. Then `--check` should read B1's nine as yes and A6's four as unknown, since they have no gate entry yet.

**N2 (nit, forward-looking; INFERENCE and PROPOSED).**
- *What the gate holds on.* B1's gate stays valid only while all 19 closure files and the interpreter identity stay the same: Python 3.14.8 at `c:\python314\python.exe`, `utf8_mode` 0, and so on.
- *The risk.* A6-R4's plan names none of the 19. But the closure includes `util.py`, `stagekit.py`, `claims.py` and `__init__.py`. If the new krylov module needs a standard module, chain or member that is not yet in `util.STDLIB_ALLOWED`, `ALLOWED_CHAINS` or `ALLOWED_FROM`, util.py must change, and B1's code version moves. Any change to the shared machinery does the same, and so does a Python patch release.
- *Proposed.*
  - A6-R4's build checks, before its review is sealed, that B1's stored `code_version` is still the value above.
  - If it moved, B1 needs a re-gate review: recompute the values and read the delta.
- *Revisit trigger:* any edit to one of the 19 files, or a new interpreter.

**Other premises of the scope draft.**
- Section 1's B1 row is right (SOURCE: c2), and so is the closure list in section 2.
- The stored evidence is in `results/claims/B1.jsonl`, as the card says.

## 6. Checks run (my own, each under `run_capped.py --mb 1024`, one at a time, reading SkeinLab read-only)

| check | what | result |
|---|---|---|
| c1_extract_proofs.py | streams `results/claims/*.jsonl` for kind-`proof` claims | 9 proof claims, all B1, lines 1-9, exit 0 |
| c2_gate_values.py | own closure walker, files digest, live pinned interpreter identity, code_version, inputs; compared with the claims and `stages.json` | all nine match, exit 0 |
| c3_bytes_and_writes.py | lemma-file bytes and delta; review-file hashes; B1-R1's checker hashes; `reviews/` absent; attribute-write scan | (a) to (c) hold; 3 benign writes listed; exit 0 |
| c4_foreign_mutation.py | in-place mutation through imported names | 3 benign entries listed (the expected exit 3 for a non-empty list) |
| c5_bound_vs_reviewed.py | bound against reviewed objects, proof files, gate read, review SHA-256s, stop | all nine OK, exit 0 |

Read-only `git -C C:\SkeinLab` commands: `rev-parse`, `status --porcelain` (clean before and after), `log`, `show --stat 2ef661d`, `diff --stat` and `diff` from `2ef661d` to `9a1d5b0` over the changed closure files, and `diff --quiet` over the 11 unchanged ones (exit 0).

**NOT RUN:**
- the test suite, `run_all.py` and `--check`. The card forbids running the author's scripts, and the gate does not exist yet.
- a re-proof of the lemmas (not needed, see section 4).
- Codex Q's checker-side review of S1 to S1-R13. The card says not to repeat it.
