# Replay Card 0072

**SOURCE.** All source/pinned identities are in BENCH-BYTES.json and SOURCE-INPUTS.json. The previous author archive or the paired 0070 regeneration code/inputs can supply only the pinned *development* arrays. The published 0070 TABLE-MANIFEST and JOIN are copied as PIN70-MANIFEST.json and PIN70-JOIN.json. Inspect their paths before materializing the 0070 data. No size-stretch scores or held-out material are needed. The raw X.npy is about 1.5 GB; leave it memory-mapped, never load it all at once. This report deliberately does not bundle X.npy or the exact advice cache.

**SOURCE.** Copy the postimages into an isolated scratch as their indicated ordinary .py names; leave all original SkeinLab files untouched. Python 3, NumPy, sklearn (discovery guide only) and SciPy (LP proposer only) are required. The tour-label checker, strict exchange certificate and LP rational checker do not make decisions from floating scores. With ROOT the read-only regenerated 0070 directory and OUT a new output directory, copy PIN70-MANIFEST.json, PIN70-JOIN.json, SOURCE-INPUTS.json, FOLLOWUP-FREEZE.md and FOLLOWUP-FREEZE.sha256 there before replay. From the isolated directory holding the postimages:

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B audit72.py raw "$ROOT" "$OUT"
    python -B advice72.py "$ROOT/cost-only/inputs/DEV-COSTS.jsonl.gz" "$OUT/EXACT-ADVICE.npz"
    python -B audit72.py exact "$ROOT" "$OUT"
    python -B discover72.py "$ROOT" "$OUT"
    (cd "$OUT" && sha256sum FROZEN-RULES.json)
    python -B evaluate72.py "$ROOT" "$OUT"
    python -B verify72.py "$ROOT" "$OUT" "$OUT/VERIFY.json"
    python -B size72.py "$ROOT" "$OUT"

Check the frozen rule digest before evaluation; then verify decision files and archive members against REPLAY-MANIFEST.json and EVIDENCE.sha256. Command versions and real clocks are in RUN.log. The primary independent rerun rederived eleven byte-identical result files; the independently repeated supplement is also byte-identical. A different NumPy/SciPy version may emit different archive bytes or propose a different LP optimum; required checks are the exact semantic and replay decisions. Do not treat a failed acceptance check as a proof.

**SOURCE.** RAW-AUDIT.json (full raw column dispositions), FALSIFICATION-TAPE.jsonl (orbit/adversary results), PROOF-CONTRAST.json (full rational replay), and FOLLOWUP.json (all size-matched costs and declined proposals) travel in the separate owner-only evidence ZIP. Their digests and the regenerated exact advice digest are in REPLAY-MANIFEST.json. The report, frozen rules, and literal three falsifications can be inspected without a library or any large table.
