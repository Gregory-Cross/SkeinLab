# Card 0009 handoff

**PASS, outside prototype only.** Seven proofs, 84/84 published ranks, nine of nine checker refusal deletions killed. Duet's only qualification is the empty partition at k=0. No mainline edit or integration.

**SOURCE.** [RESULTS.md](RESULTS.md) records the scopes and run evidence; [LEMMAS.md](LEMMAS.md) gives the proofs and bibliography. The three new Python files are under postimage/ with a final .txt suffix. The float guard only scans Python paths; these inert postimages are deliberately not imported by the repository.

**PROPOSED — for the repository writer after review.** Work from exact base 486d2876fd4bf721347b9b5ddf2496e2e5fd8305 for reproducing this receipt. In a fresh scratch checkout only, strip the final .txt from the three postimage paths. Copy run_checks.py.txt to a sibling run_checks.py, and place this package under sibling delivery/ (the replay reads its two frozen ledgers there). From the checkout root use CPython 3.13.5 or the project's approved interpreter with a memory cap. On POSIX set PYTHONPATH=.:tests, then run:

    python -B -m unittest -v test_a2_everyk test_float_guard test_s1.ImportClosure test_s1.SourceFollowerRefusals test_s1r2.ModuleWalk test_s1r2.SourceWalk
    python -B ../run_checks.py mutations
    python -B ../run_checks.py

Do not copy the replay helper to the package or alter the project guards. Preserve the boundary, count and field bindings if you adapt the certificate. The arithmetic checker trusts the reviewed lemmas and the pinned primality predicate, not the proposer’s output. Claude Math still owns integration and the project gates.

Lessons: **INFERENCE.** Delete a refusal and test its behavior, not just a list of guard names. A graph witness is only a lower bound for the published census if it belongs to that census; using at most one interior vertex made that check cheap.

New ideas: **PROPOSED.** Certify the integer Smith invariants of the canonical chromatic/AO witness, not just its field ranks. Its integral unimodular basis leaves absolute factorial or falling-factorial entries, each dividing the next nonzero size class. This would record all modular rank drops in one witness; it is not an additional result of this delivery.
