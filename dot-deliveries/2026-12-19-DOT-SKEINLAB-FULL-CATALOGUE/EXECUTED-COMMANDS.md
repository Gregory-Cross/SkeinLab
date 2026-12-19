# Card 0025 execution stages

**SOURCE.** The public protocol preceded all new study rows, at c9390b84d9472297ea128d877a3f950779cbdc80. The 21 executed source/schema/driver byte bindings were independently read from the published code lock 85207aa93fafb06aa4817f07f4717fe93e0145c3 and verified on scratch. Compiled Concorde byte-identical to the new smoke-test pin (not to 0019's historical executable). Tool/library versions and separate source archive proofs are in REPLAY.md and TOOLS.md.

Commands below are relative to a dedicated scratch. Shell process affinity did not change application settings or other processes.

    env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B test25.py
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B run25.py dev --jobs 3
    taskset -c 8 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B run25.py scale --jobs 1
    taskset -c 8 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B scale25.py --binary solver-build/source/concorde/TSP/concorde --jobs 1
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B audit25.py
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=2 python -B stats25.py train

Development core began 2026-12-19T04:10:29Z and completed at 04:15:20Z. The separate scale panel's bounded solver flag path used the pin without a DFS wrapper, passed the source round-trip controls, and ran while the isolated CPU core evaluated the core feature panel. Core training started after development auditing; no test pool opened before the separate model lock. Publication code in the optional appendix is independent of the the core populations and model selection. The executed chronology is continued in the score/scale receipt archives.

The last model-file SHA was computed 2026-12-19T04:35:35Z. After independently verifying the live model-commit bytes, sealed access to the three committed test tokens began at 04:36:19Z. Thus all model choices and coefficients were immutable before their first opening.

    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B run25.py id --jobs 2
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B run25.py annulus --jobs 2
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B run25.py checkerboard --jobs 2
    taskset -c 2-6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B stats25.py eval

Three-pool generated feature/label data finished 04:38:31Z and frozen scoring completed 04:41:28Z. A separate receipt audit reconstructed exact complete labels independently on 32 n=8 cases and checked every stored target/cohort label row against its input receipt, without modifying the fit or each named score pool.
