# Replay

All source postimages are `.py.txt`; materialize with the last suffix removed in cloud scratch, not inside SkeinLab. Use the verified 0036 freeze commit as `/tmp/d36/FREEZE_OK`. Use the public Git objects and exact inputs named in `INPUT_BINDINGS.json`; raw proof tapes and large ledgers are inside the owner-private archive bound in `EVIDENCE.json`. Source and environment pins for historic 0030 emission come from its own T0/T2/T5 release.

1. Rebuild tiny and random panels with `build_panels36.py` and check all 1,460 case digests and labels.
2. Run `test_gate36.py` and `symmetry36.py`. The latter gives actual automorphism witnesses for the fixed baseline abstentions, separate from the refinement screen.
3. With the exact emitter from `exact_columns36.py` on the replay module path, run both arms of `gate36.py` against the same panel. Read the bound named commands/logs for any supplements. Assess only the keys with exact reconstruction. The 0030 numerical proposer is a separate arm, not a verifier.
4. Review `controls/` for the independently verified exact/numerical scoring distinction and known counterexample proofs. The potential-transport proof is in `METHOD.md`.
5. Run `reconcile36.py` on the original pinned 0030 development firing CSVs plus the gate records to reproduce locked-rule coverage. This is a replay of original locked predictions, not a newly trained model.
