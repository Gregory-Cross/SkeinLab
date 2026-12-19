# Card 0036 expanded-input rebuild boundary

**SOURCE / STATUS.** Commands staged, source bytes checked, no T5 emitter launched here. The only acceptable dev inputs are the T0 sealed arrays (matched under EXPECTED.json) from public-source regeneration authorized by the freeze. A previously started T0 dev rebuild is independent of this static staging; do not treat a partial preallocated X.npy as ready.

T5A, source pin 28dab15174caa3fd73d207a4192d1d9b1e5a2f46:dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T5A/: HANDOFF.md documents original emission 09:44:46Z–09:45:06Z (20 s) and scoring through 09:45:22Z (not needed here). logs/TOOLS.txt records Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0; logs/EMIT-BINDING.json and logs/IMPLEMENTATION.sha256 bind expected outputs and source. The unchanged author run.py emit uses two one-thread workers and only T0 bench.npz development identity/size/cost fields. Some original LP columns use a wall budget; runtime differences can affect the complete feature tape. Only the exact full historical tape hash satisfies the 0036 freeze, even if modified columns are not rule-eligible.

T5B, same pin under ...-B2-T5B/: logs/COMPLETION.json gives 41.976 s summed worker emission, median 5.323 ms per case. RESULTS.md gives 46.006 s full wall including unrelated scoring, correlations and separate statistical-physics work; exact feature emission alone is feasible on the original two-worker configuration. The emission-only wrapper matches the pre-scoring run5b.py worker and storage conventions (profile_emit, chunksize=12, original lex row order, binary64 .npy) and does not call any score, holdout or physics stage. Expected feature and metadata hashes are public in logs/ARCHIVES.json and verified against the materialized source; no private archive was acquired.

After T0 is complete:

    cd /tmp/d36/rebuild
    ulimit -v 1048576
    python -B rebuild_features.py /tmp/d36/replay/full/bench/dev check --out /tmp/d36/rebuild/generated
    python -B rebuild_features.py /tmp/d36/replay/full/bench/dev t5a --out /tmp/d36/rebuild/generated
    python -B rebuild_features.py /tmp/d36/replay/full/bench/dev t5b --out /tmp/d36/rebuild/generated

Each runner refuses missing READY.json, a mismatched complete T0 digest, or source/metadata mismatch before emitting. The generated exact SHA-256 is verified before the tape may be used. The output directory must be new per arm; no overwrites or false matched status. c33r2 has equivalent staging under /tmp/d36/replay/full/; choose one staging set and run each emitter at most once. Supply generated/t5a/private/dev_features.npy and generated/t5b/features5b.npy together with their pinned source emitters and metadata only after both checks pass. A mismatch is reported as a blocker, not resolved by dropping columns or using another alphabet.
