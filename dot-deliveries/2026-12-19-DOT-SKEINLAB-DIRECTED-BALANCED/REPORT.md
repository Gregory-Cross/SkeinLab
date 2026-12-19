# Card 0058 · Directed forced-arc control with balanced truth

**SEALED · SOURCE.** The directed cut/subtour checks added exclusions on both the three HC and the three NO graphs. After assignment, **59 of 60** genuinely ineligible, assignment-open arcs were excluded with exact certificates; no truly supported arc was excluded. The exception is the common arc (0,7) on C1. Its forced subtour LP is exactly feasible even though the graph has no Hamiltonian cycle. This is six frozen eight-vertex controls, not a general equivalence or a population rate.

## Fixed panel and scores

**SOURCE.** Three supports matched by arc count within each pair (density denominator 56), with explicit bridge, hub, and two-cover constructions. PANEL.json and the freeze were sealed at 21:33:22 UTC before all runs. A1 is the cover-without-tour control with an empty unforced cut. B1 and C1 have no empty unforced cut and both admit cycle covers. The independent original-support oracle checked all 5,040 anchored orders per graph. A separate path enumeration reproduced the tour count and every forced-support label. The tape binds each row to an ordered list of arcs; all 92 arc labels are in ORACLE.json.

| Case | Arcs / 56 | Tours | Assn. exclude | Assn. tour witness | Assn. open | Ineligible among open | Cheap cut exclude | Full LP only exclude | Still open: supported / ineligible | False exclude |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A0 HC | 10 | 1 | 0 | 2 | 8 | 2 | 2 | 0 | 6 / 0 | 0 |
| A1 NO | 10 | 0 | 2 | 0 | 8 | 8 | 8 | 0 | 0 / 0 | 0 |
| B0 HC | 21 | 1 | 1 | 2 | 18 | 12 | 6 | 6 | 6 / 0 | 0 |
| B1 NO | 21 | 0 | 0 | 0 | 21 | 21 | 14 | 7 | 0 / 0 | 0 |
| C0 HC | 15 | 2 | 0 | 2 | 13 | 2 | 0 | 2 | 11 / 0 | 0 |
| C1 NO | 15 | 0 | 0 | 0 | 15 | 15 | 0 | 14 | 0 / 1 | 0 |

**SOURCE.** The HC cohort's 46 arcs include all 29 truly supported arcs (19 required, 10 optional). Its 16 assignment-open ineligible arcs all closed: eight already by cheap cut, eight additionally by full LP. The NO cohort's 46 arcs are all ineligible; 43 of its 44 assignment-open arcs closed: 22 by cut, 21 additionally by full LP. The three assignment exclusions bring total exact exclusions to 62 of 63 ineligible arcs. There were 83 full-LP candidate runs (including the 30 cheap exclusions as controls), 59 checked infeasibilities and 24 checked feasible points, no reconstruction refusals, timeouts or solver aborts. All 24 remaining arcs were assignment-open and LP-feasible; only the separate oracle distinguishes their 23 supported and one unsupported outcomes.

**INFERENCE.** The qualitative 0043 improvement over assignment reproduced in a balanced structured panel, including beyond the simple cut in both cohorts. This neither reproduces the older 500/500 finding nor contradicts it: 0043 measured a different panel, and C1 shows why an open relaxation is not a tour. The lexicographic assignment tie convention here differs from 0043's use of the solver's selected assignment. It can change whether a genuine supported arc appears as an assignment witness or an open arc, not whether an arc with a supported cover but without any tour requires a later exclusion.

## What the exact certificates prove

**SOURCE.** Forced assignment uses the lexicographically first supported successor permutation, with a Hall-deficient row subset when there is none. A separate enumeration of all 8! successors confirms the lexicographic choices and every assignment refusal. The cheap cut restricts to arcs compatible with forcing e (other arcs at its tail row and head column are zero), then records a nonempty proper set with no outgoing arc. For the full arm use the degree equations, forced arc \(x_e=1\), nonnegative supported-arc weights, and \(x(\delta^+(S))\ge1\) for each of the 254 nonempty proper \(S\). This matches the directed constraints in the pinned Card 0043 code, not an undirected cut bound.

**INFERENCE.** Any supported Hamiltonian cycle through e supplies a feasible incidence vector for those constraints. A Farkas certificate is a nonnegative rational row combination with nonpositive column coefficients and positive combined right-hand side; applied to a nonnegative candidate vector it is impossible. Assignment-tour witnesses prove arc support; an exact fractional LP point does not.

**SOURCE.** HiGHS/SciPy only proposed rational-reconstructed points or multipliers; all counted LP decisions passed a separate standard-library checker rebuilding the rows and checking exact Fractions. CANDIDATES.json contains the candidate tapes, CHECKED.json their independent dispositions. Three negative certificate controls (empty row combination; broken forced primal; negative multiplier) failed replay, and a valid tour primal passed. No source-guarded production module or phase was changed.

## Why the miss survives exact replay

**SOURCE.** On C1 the only supported successor permutations are \(P=(0,7,1,2)(3,4,5,6)\) and \(Q=(0,7,3,1)(2,5,4,6)\). The lex control finds exactly these two covers, neither a tour. The checked primal on (0,7) has value 1 there and 1/2 on all 14 other arcs. It is exactly \((P+Q)/2\) in arc incidence notation.

**INFERENCE.** They share only 0→7. On the other seven tails, \(P^{-1}Q=(7,6,1,2,4,5,3)\) is one cycle, so a supported assignment cannot switch covers within that alternating component: it chooses either cover throughout. For a nontrivial cut, if both covers exit then the average sends at least one unit out. If one does not exit, that side is one entire cycle of that cover; the other cover exits it twice. Thus every cut passes in the average, and forcing the shared arc changes nothing. This is an exact forced-LP false feasibility, not a false exclusion or a solver timeout. The other 14 C1 arcs do close.

## Replay and work estimate

**SOURCE.** Fresh outputs from the staged folder, always without Python optimization:

    python -B make_panel.py.txt fresh-panel.json
    cmp PANEL.json fresh-panel.json
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B propose.py.txt PANEL.json fresh-candidates.json
    python -B oracle.py.txt PANEL.json fresh-oracle.json
    python -B replay.py.txt PANEL.json fresh-oracle.json fresh-candidates.json fresh-checked.json
    python -B verify_cover_schedule.py.txt PANEL.json fresh-candidates.json

Inspect the counts (not timing bytes) against CHECKED.json, or replay the delivered tapes directly. RUN.log binds the actual run clocks. Measured subprocess-internal totals across six cases: 6.2 ms assignment, 12.0 ms cheap cut, 351.0 ms full LP candidate generation (83 calls of the forced pipeline, with some also requiring a dual LP), 81.6 ms independent replay including truth cross-check and negative controls. The 351 ms plus replay is not a separate optimized cost measurement on the 29 incremental closures because all open arcs, including cheap exclusions, were intentionally replayed. Measured end-to-end proposer process wall time was about 0.90 s, including startup. These are one-run author measurements.

**PROPOSED.** A panel of 100 pairs at this same size means 200 exact oracles of 5,040 anchored orders each (1,008,000 orders), at most 11,200 forced-arc decisions, and at most 288 LP rows per forced attempt. At the frozen 30-second per-instance candidate cap, the serial cap budget alone would be 100 minutes before startup/checker/reporting. Budget on that basis, stratify SCC and cover properties, and keep HC and NO cohorts separate. No larger panel was run.
