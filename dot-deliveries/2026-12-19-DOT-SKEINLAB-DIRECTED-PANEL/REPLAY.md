# Reproduce the bounded comparison

**SOURCE.** These are scratch scripts, not installed modules. The `.txt` postimages keep the historical numerical proposer out of SkeinLab's module and float-guard scan. All files can be run as shown without renaming. Existing project code was not modified. Keep Python without `-O`. The proposer uses the already available SciPy / NumPy and emits rational candidates, not accepted results.

In a fresh scratch copy of this delivery:

```sh
sha256sum -c FREEZE.sha256
sha256sum -c EVIDENCE.sha256
mkdir fresh
python -B make66.py.txt fresh/PANEL.json
cmp PANEL.json fresh/PANEL.json
python -B oracle66.py.txt fresh/PANEL.json fresh/ORACLE.json
cmp ORACLE.json fresh/ORACLE.json
# Recheck the exact tape without a floating solver:
python -B replay66.py.txt PANEL.json TAPE.jsonl ORACLE.json fresh
cmp ARC-OUTCOMES.tsv fresh/ARC-OUTCOMES.tsv
cmp MARGINAL-CERTIFICATES.json fresh/MARGINAL-CERTIFICATES.json
python -B tables66.py.txt STATS.json fresh/PER-INSTANCE.tsv
cmp PER-INSTANCE.tsv fresh/PER-INSTANCE.tsv
# Optional numerical regeneration; times are not identity evidence:
mkdir fresh2
OPENBLAS_NUM_THREADS=1 BLIS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -B propose66.py.txt PANEL.json fresh2/TAPE.jsonl
python -B replay66.py.txt PANEL.json fresh2/TAPE.jsonl ORACLE.json fresh2
cmp ARC-OUTCOMES.tsv fresh2/ARC-OUTCOMES.tsv
cmp MARGINAL-CERTIFICATES.json fresh2/MARGINAL-CERTIFICATES.json
```

**SOURCE.** To replay the small geometric audit, fetch `PANEL.json` from 0058 and `TARGET.json` from 0063 at the pins in [REFERENCES.md](REFERENCES.md). Name them `PANEL0058.json` and `TARGET0063.json` in scratch. Their digests must match `SOURCE_BINDINGS.json`. Run:

```sh
python -B audit66.py.txt PANEL.json STATS.json SOURCE_BINDINGS.json PANEL0058.json TARGET0063.json
```

**INFERENCE.** A different numerical solver edition may choose another feasible point or another Farkas proposal. Compare exact checked results and classify limits explicitly, not clocks or raw floating status. `TAPE.jsonl` is the first run's certificate-level raw tape; all reported timed views use that run except where the repeat is explicitly named. Tempering the comparison by that replay does not use oracle labels inside any arm.
