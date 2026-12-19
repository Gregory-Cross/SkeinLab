# Replay

Materialize the postimages as Python files in a fresh scratch directory; the recorded commands use `/tmp/d35`. The source tree is untouched. `FREEZE_OK` was created only after the freeze was remotely verified. A reader can put the verified freeze commit ID in that marker before replay. Main code uses existing Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 / HiGHS; the independent hit checker uses only the standard library.

```sh
cd /tmp/d35
mkdir -p runs
ulimit -v 1048576
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for arm in n7 n8a n8b hill prism; do
  python -B -u scan35.py "$arm" > "runs/$arm-RUN.log" 2>&1
done
python -B -u minimize35.py > runs/minimized-RUN.log 2>&1
python -B summarize35.py > runs/AGGREGATE.json
python -B check35.py runs/*-hits.jsonl runs/minimized.jsonl
```

The private archive contains the original compressed primal-dual receipts, including every completed candidate, the ordered frozen population rows and the all-hits audit. It is not necessary to reconstruct the random outcomes from the report.
