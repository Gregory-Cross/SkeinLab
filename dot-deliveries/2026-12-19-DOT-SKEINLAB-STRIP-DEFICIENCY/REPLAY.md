# Replay card 0034

Public Card 0031 parent: `d1e51d930ed5a58335aca705fe63bc21087eb48f`. Obtain that object from SkeinLab, and use a scratch copy only. There are no changes to SkeinLab modules. Copy delivered `.py.txt` postimages into scratch as `.py`. Commands were run with Python 3.12.16. Timing is wall UTC per invocation, not a performance comparison. See each script's help/source for the original inputs; entries under `logs/` are the bound results, not new authorities.

- The main replay enumerates covers on the two sides. Its independent cross-check enumerates vertex-by-vertex (including degree covers later rejected for cycles); compare descriptors, rank, and right kernels, not search-node/cover counters across the two scripts.
- The cylinder matrix checks use only the published four basis chunks. The independent projection check reads the archived row bitstrings, recomputes the rank, and checks the row weights; separate evidence re-derives bitstrings from matchings and tests the self-matrix.
- The seed trial changes only the initial witness source. Replays use the inherited Card 0031 files, delivery `logs/inputs-t16.json` and `logs/PANEL.csv`. Output under the separate private archive includes raw evidence and check logs; its SHA-256 is recorded in `EVIDENCE.json`.
