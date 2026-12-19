# T3 replay map

- `logs/synthetic-tests.log` is author-side unit-test output. These include all 1,024 pairs of excluded and forced seed subsets compatible with a distinguished labelled 5-cycle, each replayed under three queue orders, plus ties and forged receipts. This is a structural finite test, not a label-free optimization benchmark.
- `logs/BOUND-FIXTURES.json` records two state-adaptive and two fixed-root exact runs on a (K_5) integer fixture and two one-query arms on one (K_4). Replayed by the independent `fixturecheck30.py.txt`, which uses Prüfer codes (proposer enumerates connected nonroot edge subsets).
- `logs/CASES.csv` is one row per named development graph. `logs/cases-NN.jsonl` has the initial exclusion mask, exact O and R labels as masks, and every event under each of lex/reverse/salted-random processing. Force and exclusion witnesses are graph-local, not fit-dependent. Each record is `[id,n,screen_mask,O_mask,R_mask,[lex_trace,rev_trace,random_trace]]`.
- `logs/SAMPLE.json` gives the actual cohort and exact number of tried seeds, and ties these to the T0 NPZ file. `logs/CASCADES.csv` is one row per oracle intervention, including each feature used in the descriptive score, and `logs/seeds-NN.jsonl` provides its independent replay material. Each record is `[id,edge_index,trace]`, starting from that case's verified final `(D,F)` plus the designated exact-E seed in `D`.
- `logs/SUMMARY.json` is generated from the readable logs by `replay_ripple30.py.txt`. It does not import the logical proposer, pinned exact DP, T2 rule logic, or any figure from the written report. `logs/RESIDUAL-*.csv`, when present, are advisory firing rows (not certificates).
- Setup and commands are in [METHOD.md](METHOD.md). INPUT_BINDINGS refer to frozen files plus hashes or checked commit identities. OUTPUT_BINDINGS was added last after the sources and logs were finalized. Do not use benchmark outcomes as held-out evidence.

## Delivered public/owner-private split

**SOURCE.** Public numerical shards are `CASES-NN.csv` and `CASCADES-NN.csv`, keeping the same column schema as the unsharded reconstruction. Run `python -B replay_ripple30.py /path/to/public/logs --public-numbers`; its bytes match the public `SUMMARY.json`. To replay individual deductions, copy the public logs and extract the owner-private `SkeinLab-0030-T3-Full-Receipts.zip` into the directory above their `logs/` subfolder, then run the same command without `--public-numbers`. The full certificate replay and the public numerical replay yield identical summary bytes. Public metadata [records the SHA-256 of the archive and each member](logs/FULL-RECEIPTS-PRIVATE.json). The private archive contains only generated development results and no held-out material.

## T2 residual advisory receipts

From scratch, add T2's `rules30.py` and T0's pinned `label19.py` to the Python import path. Use `residual_t230.py` with the sealed T0 bench, the pinned COLUMN-BLOCKS TSV, the private `state_mask.npz` from the proof archive, and the appropriate T2 `rules-frozen.json`. For the expanded arm pass both T5 emitters, metadata, and their development feature matrices via the upstream `--extra EMITTER METADATA FEATURES` arguments. No features are refitted. The filenames and hashes of both frozen artifacts are in the bindings.

Run `python -B pack_residual30.py /path/to/public/logs` to derive [RESIDUAL-AGGREGATES.json](logs/RESIDUAL-AGGREGATES.json) directly from the public `SHOTS-ARM-NN.jsonl` files. Each row is `[id,n,[[rule,orig_E_mask,residual_E_mask,residual_O_mask,residual_R_mask],...]]`; the four masks are hex and bit (j) is canonical local edge (j). Masks preserve union membership as well as individual rule contributions. The optional owner-private expanded row archive `SkeinLab-0030-T3-Residual-Firings.zip` keeps every individual firing CSV row. [Archive and member hashes](logs/RESIDUAL-FIRINGS-PRIVATE.json) are public. The representative labelled edge/atom traces in `RESIDUAL-PROBE-*.json` can be reconstructed with `residual_trace_t330.py`, which uses the same catalogue arguments plus the rule ID and desired exact label. That script calls an established, capped independent solver only to produce a priced witness *after* a finite advisory falsification; it has no role in rule emission or exact feature computation.

Executed in this lane after the freeze, with symbolic paths for replay:
```sh
python -B run_ripple30.py T0/dev logs state_mask.npz
python -B replay_ripple30.py logs
python -B replay_ripple30.py public/logs --public-numbers
python -B residual_t230.py T0 COLUMN-BLOCKS.tsv state_mask.npz base/rules-frozen.json RESIDUAL-BASE.csv
python -B residual_t230.py T0 COLUMN-BLOCKS.tsv state_mask.npz expanded/rules-frozen.json RESIDUAL-EXPANDED.csv --extra T5A/emitter.py T5A/feature_metadata.json T5A/dev_features.npy --extra T5B/emit5b.py T5B/features5b-metadata.json T5B/features5b.npy
python -B pack_residual30.py public/logs
```
