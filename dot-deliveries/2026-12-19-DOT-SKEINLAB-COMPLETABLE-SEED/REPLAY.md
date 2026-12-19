# Replay from public sources

**SOURCE.** The code uses only standard-library exact integer operations; there are no writes to SkeinLab modules and no installation. Run the three scripts in an empty cloud scratch directory, with the delivery folder passed as `DELIVERY`.

```sh
python -B "$DELIVERY/postimage/seed57.py.txt" "$DELIVERY/FREEZE.md" replay
python -B "$DELIVERY/postimage/audit57.py.txt" compact replay/t06-census.json replay/t08-census.json
```

Create `compact` first. The frozen annex allows the width-8 run only after the exhausted width-6 obstruction. The per-width full census JSON includes complete path covers, exact adjacency including removals and additions, and both component partitions. Its SHA-256 and length in `logs/COMPONENTS.json` identify the full canonical output; time-varying run logs are separate. Each compact TSV has one line per concrete cover. Interpret hexadecimal mask bit `j` as selecting the zero-based edge `cut.past[j]` of that case. `port_mate_id` indexes the matching in `descriptors_by_id` in the manifest, using vertex labels, not port-index labels. `necessary_component_min_id` gives the smallest cover ID in its component, or `-` for an excluded vertex. All vertices labelled compatible have singleton components in the compatible-only graph. Every allowed move can also be reconstructed by testing whether two covers differ in exactly two removed and two added edges on the same four distinct endpoints.

For the historical cross-check, obtain `run44.py.txt` and `cut34.py.txt` from the 0044 pin in [REFERENCES.md](REFERENCES.md). Copy them in scratch as `baseline/run44.py` and `baseline/cut34.py` (the latter is byte-identical to 0034's bound `postimage/cut34.py.txt`). Then run:

```sh
PYTHONPATH="$PWD/baseline" python -B "$DELIVERY/postimage/replay34_check.py.txt" replay/t06-census.json replay/t08-census.json
```

**SOURCE.** The historical replay is a cross-check, not a substitute for the two complete concrete enumerations. The two move-graph constructions in the new replay do not depend on the historical code.
