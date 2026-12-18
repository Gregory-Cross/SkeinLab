# Erratum 1 to handoff S1-R9

Status: correction of two sentences in `handoffs/S1-R9.md` (SHA-256 `bbc860acddc2c54a94330fa2f875d62a32df7745864c98101888bf96d09ec08d`), which stays as sealed. Written 2026-12-17T06:05:29-06:00.

SOURCE (`results/stages.json` against S1-R8's published `stages.json`, the copy `r8tree/results` in the scratch folder):
- the code version changed for A1-A2, A3, A4, A5, A6a, A6b, A6c; it is unchanged for B1 (`1dc8cd89b4cfcc93dd933176cbdf03f688f5547c773230eb95f30ff3b96dbadc`).
- S1-R9 changed only `skeinlab/dispatchwalk.py`, and B1's module closure does not reach it. This is the cause of the
  comparison's first failure, which S1-R9.md does record correctly.

Corrections:
1. "Consequences", first point. It read: "dispatchwalk changed, so every stage's code version changed, and all 13 proofs
   still read unknown, pending a review of S1-R9's bytes." It should read: "dispatchwalk changed, so the code version
   of every Track A stage (A1-A2 to A6c) changed; B1's is S1-R8's. All 13 proofs read unknown as before (no review is
   recorded), pending a review of S1-R9's bytes."
2. "Checks run", the runs point. It read: "every code version changed, and a full run is the clean evidence". It should
   read: "every Track A code version changed (B1's did not), and a full run is the clean evidence".

Neither correction changes a check's result or a file the handoff binds.
