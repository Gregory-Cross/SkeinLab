# Evidence and replay

**SOURCE.** All new executable postimages use .txt in the delivery. Copy only the named files into isolated scratch without their final .txt extension. Do not put them under the project package, change any existing SkeinLab file or run a project integration. Verify the hashes in EVIDENCE.sha256 before replay.

**New proof-only replay (standard library, no original tape):** place check75.py and audit75.py alongside PROOF-RESULTS.json and PROOF-RECEIPTS.json; run python -B audit75.py. The graph costs, actual tours, finite certificate payloads and exact BOX primal/duals are embedded. The new checker uses integers and Fraction; it imports no proposer, floating solver, catalogue or scoring script.

**Original historical replay (owner with the sealed 0073 exact tape):** place only CASES.json, PANEL.json, PANEL.sha256 and LADDER.json in inputs/0073/ after verifying against 0073's public TAPE-MANIFEST. The equivalent public CASES.json is bound to the same hash. Restore RUNG-TAGS.tsv from the 0073 public pin. Copy the old 0073 postimages fixed73.py.txt, lp73.py.txt and rungs73.py.txt to the replay working directory as .py. Copy 0068 star68.py.txt and check68.py.txt likewise. Restore the .py versions of our prepare75.py, proof75.py and propose75.py and run:

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
    python -B prepare75.py
    python -B proof75.py
    python -B audit75.py

The new proposer may call HiGHS for the fixed eight BOX optimizations. Rational equality and both feasible sides are mandatory before an optimum is reported, and proof-only replay requires no optimizer. Timing fields are expected to differ. Raw historical PANEL/LADDER and private predecessor files are **not included** here.

**Feature score replay without fitting:** use the delivered anonymous first-step costs CASE-INPUT75.json and MATCHES.json. From the owner-private replay archive bound by TAPE-MANIFEST.json, unzip MATCHED-FEATURES.npy.gz to FEATURES.npy; put it, FEATURE-COLUMNS.json and FEATURE-EMITTER.json under features/. Copy compare75.py.txt, prepare75.py.txt and check75.py.txt to scratch as .py, then python -B compare75.py features. The stage that recomputes the pairs does not call any feature generator.

**Feature regeneration:** restore inputs/0070/SCHEMA.json, inputs/0071/SCHEMA71.json, inputs/0073/FEATURE-SCHEMA.json; copy pinned features73.py, kinds70.py, emit71.py and kernel71.cc, then pinned legacy/run25.py, legacy/whole25.py and the individually listed legacy/lib modules into scratch. The old source files are precisely listed in SOURCE_BINDINGS.json. The library names in that binding are relative to legacy/. The new emitter CLI receives only the anonymous cost file and its seal. It does not consume MATCHES.json or PANEL/LADDER. Run:

    g++ -x c++ -std=c++17 -O3 -Wall -Wextra -Werror kernel71.cc -o kernel71
    mkdir -p features
    python -B features75.py CASE-INPUT75.json CASE-INPUT75.sha256 features
    python -B compare75.py features

Use the thread environment above and the measured versions in FEATURE-EMITTER.json for a byte comparison. Keep the exact proof replay and the approximate feature replay distinct. This analysis uses no held-out load and fits no model; it invokes the frozen cost-feature routines only.

**Audit logs.** FEATURE-WIRING-FIRST.log records the early assertion stop from a wrapper arity typo, 1,155 instead of 1,122. Fixing the arithmetic changed neither the frozen 1,000+52+70 schema nor any comparison. It occurred before fitting any features. No proof, compute cap or measurement budget was relaxed.

