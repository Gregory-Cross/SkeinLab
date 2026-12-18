# Card 0008, KR-Q R1 results

**PASS for the requested F1–F3 corrections.** The existing guards pass unmodified, all 26 explicit checker-refusal deletions were caught, and all nine certificates are unchanged. This is a postimage delivery, not mainline integration or proof-gate approval.

## F1: preserved project guards

**SOURCE.** Tested on the exact public base `486d2876fd4bf721347b9b5ddf2496e2e5fd8305`, with the three postimages copied to their real `.py` destinations in a scratch checkout. No tracked file was changed.

| Check | Result | Evidence |
|---|---|---|
| Original `test_float_guard.py` | 5/5 PASS, including the whole-tree token scan and strict committed claims read | `logs/float-guard-landing.log` |
| Original module walker and source-walk selections | 36/36 PASS: S1-R2 ModuleWalk/SourceWalk, S1-R3 ModuleWalk/SourceWalk, S1-R5 ModuleWalker, S1-R6 PackageAliases, and A6-R4 checker's no-proposer test | `logs/guard-module-and-source.log` |
| Original snapshot/source-binding controls | 6/6 PASS: S1-R3 Snapshot, PackageCopy and Probe | `logs/snapshot-binding.log` |
| Direct source digest and module closure probes | PASS for the old checker, KR-Q checker and proposer; KR-Q closure excludes the proposer | `logs/direct-source-binding.log` |
| New targeted tests | 8/8 PASS; uncompressed quotient control through t=14 | `logs/krq-tests-and-mutations.log` |

**INFERENCE.** The changes keep the two distinct quotient algorithms: an ordered oriented cycle and an unordered matching completion. Explicit per-call dictionaries replace decorators and closure-based caches; integer cross-multiplication replaces Fraction division in the proposer. The checker imports no proposer. Both guard suites and an independent read-only check cover the exact revised sources. These tests do not change what any current stage has reviewed.

**SOURCE (packaging).** This is a fresh branch at the stated main pin, not a merge of the old delivery. Every delivered Python file has suffix `.py.txt`. The unchanged repository scanner selects filenames ending in `.py`; the standalone delivery contributes none. The float guard ran with both the `.py.txt` delivery copy present and the real `.py` files installed in scratch. To apply after review, copy only the three postimages to the corresponding paths, dropping the final `.txt`. The helper scripts in logs are for evidence replay, not integration.

## F2 and F3: exact refusals and mutation evidence

**SOURCE.** The checker evaluates the full quotient residual, uses `divmod`, refuses any remainder, and refuses a kernel outside 0..N before returning a rank. It also checks total orbit mass, each row's degree, and weighted reciprocity. On SkeinRev's t=4 shared all-ones quotient fault, with q=2−x, the residual is zero but the trace quotient is 3/2; the checker refuses DIV, not rank 2. Without DIV that particular witness instead reaches the new BALANCE refusal. A distinct balanced t=6 fixture passes residual, mass, degree and reciprocity; its quotient is 90/7, and deleting DIV returns the asserted wrong rank 3. The tests separately hit both range boundaries.

**SOURCE.** F3 compares exact exception class and complete message for each negative. The mutation test inventories all 26 explicit refusal sites, removes exactly one raise at a time in memory and checks the same input. Without the guard, 21 mutants return a specified rank and five produce a specified different first refusal. No crash or unclassified exception is counted. The exact case-by-case results are in `logs/krq-tests-and-mutations.log`. Bad sizes include odd, zero, negative and above range; separate negatives cover tuple shape, noninteger and subclass entries, coefficient count and sign restrictions.

**INFERENCE.** Dual construction and the extra invariants are complementary safeguards, not a guarantee against all shared errors. The proof and results are unchanged; the old floor operation is no longer used without an exact trace check.

## Reruns

**SOURCE.** Each new matrix, orbit population tuple and polynomial equals the exact sealed Card 0006 value, not merely its reported rank. Timings are proposer plus checker wall nanoseconds, excluding interpreter startup; the cap and command timestamps are recorded in `logs/platform.log` and `logs/run-order.log`. Predictions were written and hashed before each R1 check. The ranks were already known, so this is not a blind or held-out look.

| t | Prediction | Checked rank | Kernel | Wall ns |
|---:|---:|---:|---:|---:|
| 2 | 1 | 1 | 0 | 74,572 |
| 4 | 3 | 3 | 0 | 216,836 |
| 6 | 15 | 15 | 0 | 346,991 |
| 8 | 105 | 105 | 0 | 1,032,991 |
| 10 | 945 | 945 | 0 | 2,909,860 |
| 12 | 9,933 | 9,933 | 462 | 7,884,982 |
| 14 | 114,114 | 114,114 | 21,021 | 18,411,221 |
| 16 | 1,383,525 | 1,383,525 | 643,500 | 76,579,189 |
| 18 | 17,393,805 | 17,393,805 | 17,065,620 | 207,456,355 |

**SOURCE (environment).** All final runs used the preinstalled Linux CPython 3.13.5, hash seed 0, no optimization and an address-space cap of 1,048,576 KiB. An initial 3.12 probe could not bind even the unchanged old checker exception class because the pinned source walker uses class first-line metadata; no source guard was adjusted. This does not reproduce the project's Windows CPython 3.14.8 gate.

**NOT RUN.** Whole repository suite, native Windows runs, stage integration, live proof-gate requalification, or a new held-out exercise. The known-value and evidence-scope caveats F4/F5 remain separate from F1–F3.
