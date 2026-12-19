# Replay in scratch, not in the integration checkout

Copy the .py.txt postimages to a scratch directory, removing only their .txt suffixes. Put proposer and checker files in that scratch directory or set PYTHONPATH to include both. Python standard library only. No native build.

```sh
python -B basis31.py path/to/logs/cylinder-t20
python -B test_check31.py
```

The first command independently checks 512 linearly independent, concrete width-20 cylinder witnesses in the committed public files. Its census metadata is intentionally restricted to this certificate subset, not the 1,200-row tape. To replay the whole panel, verify the owner-private ZIP and member digests in logs/ARCHIVE.json, extract in scratch, and run:

```sh
python -B check31.py inputs.json receipts.jsonl --summary recomputed.json
python -B audit_stage31.py inputs.json stages-recomputed.json
```

Compare to logs/CHECKED.json and logs/STAGES.json. See CONTROLS.md for the three separately checked control families. To regenerate the proposer tape, run python -B run31.py NEW_OUTPUT --freeze-marker FREEZE_OK in scratch, with a marker holding the independently verified published freeze commit. Only the marker path was parameterized for delivery; the author run used an equivalent fixed path and the same frozen node, row and move budgets. The sorted input shards regenerate inputs.json by concatenating their JSON arrays in width order and serializing with sort_keys=True, separators=(',', ':'), then one final newline. The receipt checker does not import the proposer. No timing or exact TSP solve is part of either replay.
