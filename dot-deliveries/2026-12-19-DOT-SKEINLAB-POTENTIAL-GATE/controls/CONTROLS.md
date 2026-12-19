# 0036 · Negative controls and historical random-probe replay

**All five permanent controls reject their bound candidate.** Independent anchored tour enumeration verified the original and shifted labels. All five targets are optional, so finding a single optimum containing the target and a tied avoiding optimum disproves the corresponding exclusion. The frozen 0030 predicates were evaluated twice: by the pinned scorer and a separate literal implementation of strict ordinals, the saved contexts and the comparisons. Both agreed.

| Historic view and candidate | n | Target | Vertex potential | Atom scores | Exact optimum | Optimal tours using target / total |
|---|---:|---|---|---|---:|---:|
| Base multi-03 | 5 | 0–1 | none | −4096, 0 | 9 | 6/12 |
| Expanded multi-01 | 8 | 0–2 | none | 3337, 3944 | 10 | 1/13 |
| Expanded multi-07 | 8 | 0–2 | (2, −1, 3, 2, 2, 0, 1, 3) | −3641, 3034 | 34 | 1/13 |
| Expanded multi-06 | 8 | 0–2 | (3, 2, 3, 3, 2, 0, 2, 3) | 3640, 4096 | 46 | 1/13 |
| Expanded multi-08 | 8 | 0–2 | same as multi-06 | 4096, 3640 | 46 | 1/13 |

**SOURCE:** The three shifted fixed controls reproduce SkeinB2’s already-known refutations, not new discoveries. Both conditional optima equal the shown optimum in every row. The underlying n=8 base remains the published expanded multi-01 witness. The potential vectors add constants 24 and 36 to every tour, respectively; exact enumeration confirmed the *same list* of minimizing tours, not just the target label. Zero costs are allowed on this domain. Complete readback inputs, cost IDs, counters, scores, original fit-family metadata, and UTC windows are in `logs/FIXED.jsonl`.

**Independent exact features:** Fifteen cheap columns matched the native 0030 ordinals on the four distinct fixed matrices, including the quantitative raw landscape counts and proximity/tropical windows. The same 15 each agreed on the rational half-scale images; all tour labels and the full optimum sets also matched. For the shifted multi-07 witness (which uses an extra legacy tree column), an independently computed neighbor-joining topology and rational nonnegative least-squares KKT certificate reproduced all 28 native tree feature ordinals. The minimum positive within-city fitted-distance gap was 1/120. See `logs/EXACT-COLUMNS.jsonl` and `logs/TREE-EXACT.jsonl` for the exact tree gradient, lengths, topology and checks. The old n=5 and n=8 counterexamples also use other pinned numerical fit emitters; their threshold checks are exact on the emitted ordinals, not general theorems about their numerical fits.

**SOURCE / INFERENCE (nonconstant second family):** On `n≤9`, `curvature__knn_edge` is identically true: its directed nearest list has `min(8,n−1)=n−1` entries, hence all other cities. On every such graph its entire ordinal vector is zero. Expanded multi-08's nominal curvature family adds no varying fit on the frozen small-size corpus; the other varying non-control family is the landscape emitter. This is why an exact protected firing remains a valid counterexample but the candidate is not a genuinely two-family rule on that corpus. Weighted-colour non-discreteness causes the landscape emitters to abstain; it does not cause *all* old rules to abstain, as the symmetric base n=5 negative control illustrates.

## Historical huntpot, separate from the three fixed reproductions

The random schedule used seed `0xB0A7`, costs 0..4, 400 base matrices at each n=6,7, a uniformly chosen protected edge per base and ten proposed potentials in [−2,4] for each base. Exactly 1,789 n=6 and 1,366 n=7 shifted costs stayed nonnegative. Exact recomputation verified the full optimum tour list and labels on each of the **3,155** admitted shifts. Five candidates were tested per admitted shift (**15,775** evaluations). It found **one** protected firing, for expanded multi-08: n=7, base draw 197 and potential draw 2 (zero-based), edge 2–3, label O, 1/3 minimizing tours, optimum 35, atom scores (3891, 3686). All other counts were zero in this random schedule. The published targeted orbit checks, not the random schedule, supply the two other refutations. These are bounded tests, not validation of any rule with zero hits. See `logs/HUNT.jsonl` for counts, witness data and clocks.

## Replay

Materialize the paths in `MATERIALIZE.tsv` from pinned 0030 `28dab15174caa3fd73d207a4192d1d9b1e5a2f46` (source path then scratch name). Stage the postimages with the `.txt` suffix removed. Pass the verified 0036 freeze marker. Use a fresh output destination.

```sh
python -B controls36.py fixed FREEZE_OK . FIXED.jsonl
python -B controls36.py hunt FREEZE_OK . HUNT.jsonl
python -B audit_exact36.py FIXED.jsonl EXACT-COLUMNS.jsonl
python -B audit_tree36.py FIXED.jsonl TREE-EXACT.jsonl
```

The random reproduction uses the frozen public fitting/scoring code, Python 3.12, NumPy/SciPy, and a clean scratch copy. No private reviewer script is needed for replay.

## Additional new orbit witnesses for already-killed rule identities

These were proposals from the separate numeric scan; each now has invariant-label replay and an exact feature certificate, as well as matching native scores. They are new orbit witnesses, not new killed-identity counts.

- **Base multi-03 and any-02:** Start from all-ones K5 and apply original p=(4,4,2,2,3). Edge 0–1 is optional in 6/12 optima, and scores are (−4096,0) and (−4096). Rational NNLS gives the exact tree ranks. On this complete small neighbor support, the spectralgraph weight orders by the exact clipped rational argument of the increasing exponential; no numerical exponential value is needed. A two-pass, 11-trial local minimization removes the last three potentials, p=(4,4,0,0,0), preserving both firings and yielding conditional optima 21/21. This is not a global minimum. See `logs/BASE-POTENTIAL-AUDIT.jsonl` and `logs/BASE-POTENTIAL-MIN.jsonl`.
- **Expanded multi-01 and multi-07:** Tiny instance `79bf80af2d0f855cc8e660e58c6cda84ad69efacb72fa6e89b4af502044f8c7b`, p=(0,2,2,−1,1), edge 1–2 optional in 1/3 optima, optimum 17. Scores are (2730,4096) and (−4096,2730). The multi-07 tree column has a rational NNLS KKT witness with minimum fitted gap 2/33. For the multi-01 MDS column, five disjoint rational determinant sign-change brackets isolate the five eigenvalues of the centered Gram matrix; an interval spectral-projector calculation then separates every adjacent squared-distance comparison before computing the ordinal. NumPy proposed brackets but did not certify them. See `logs/NUMERIC-01-AUDIT.jsonl` and `logs/NUMERIC-07-AUDIT.jsonl`.

## Independent audit of the final full-panel gate witnesses

Starting from the original and shifted cost vectors in the final expanded gate result, a separate checker regenerated every Hamiltonian tour, the two exact conditional optima and the full optimum set. It then re-ran the pinned original emitter on denominator-cleared inputs and independently calculated the fixed ordinal-context predicates. All six checked shifts and compiled predicate scores agreed. The exact port operates directly on the fractions; denominator clearing here is for the pinned numerical check, not a rounding of the witness.

| Expanded rule | n | Edge | Label | Forced / avoiding optimum | Ordinal scores |
|---|---:|---|---|---|---|
| multi-08 | 7 | 1–6 | O | 25/2 / 25/2 | 3891, 3686 |
| multi-06 | 7 | 0–2 | O | 15/2 / 15/2 | 3686, 3891 |
| any-08 | 7 | 0–1 | O | 9 / 9 | 3686, 3686 |
| any-05 | 8 | 1–7 | O | 9 / 9 | 1365 |
| any-06 | 8 | 0–2 | O | 15 / 15 | 3640, 4096 |
| any-02 | 8 | 3–4 | R | 77/2 / 81/2 | −3640 |

The first two are new witnesses for previously refuted multi-fit rules. All four unrestricted any-fit identities in the table were previously unrefuted. In particular any-02 fires on an edge required by the **unique** optimum, not just another optional edge. See `logs/EXPANDED-GATE-AUDIT.jsonl`. Replay with `python -B audit_gate36.py expanded FINAL_GATE_RESULTS.json . EXPANDED-GATE-AUDIT.jsonl`. The fixed witnesses and numerical-proposal audits above are separate from these six final-panel witnesses.

## Exact refutation of the old base arm’s only finite survivor

**Base multi-07, cost-only wheel variant:** K7 case `eeea7953be2eaca2e36cfa5cfa291da4c305ac7946b120ded765ece86d0b44bf`, edge 0–3, p=(2,0,0,2,−1,0,0). The target is optional in 2/14 optimal tours, OPT=forced=avoiding=15. Both exact and original scores are (3891,3072), clearing thresholds 3822 and 2821. The native-coordinate variant is outside this witness.

For the Isomap column, the K7 graph uses all edges in its k-nearest support; exact Floyd relaxation recovers the path metric. Rational LDL inertia isolates its leading positive eigenvalue from the other eigenvalues, and interval elimination certifies a rank-one coordinate. The only fitted ties among incident edges come from identical geodesic rows 4 and 5; their equality is exact. Strict normalized fitted gaps were certified greater than 1e−5. For the wheel, separately isolate the top two eigenvalues of the centered original squared costs and bound a coordinate for each. Positive axis rescaling or sign choice does not change undirected cyclic adjacency. Exact angular comparisons put 0–3 outside the wheel for both tied minimal-row-sum hubs, 4 and 5. Thus the target is outside the wheel tour and its binary feature ordinal is 0 irrespective of the rim-edge insertion tie. `logs/BASE-07-EXACT.jsonl` contains the exact eigenvalue brackets and circular orders. The first run’s missing import refusal is preserved as a tooling error.

The frozen two-pass single-coordinate minimizer proposed zero and half of each nonzero potential (12 attempted moves). None produced a native firing, so it retained the original shift; this is only a scoped local search. The exact witness and conditional optima were checked again. See `logs/BASE-07-MIN.jsonl`.

```sh
python -B audit_base07_36.py CANDIDATES.jsonl . BASE-07-EXACT.jsonl
python -B min_base07_36.py BASE-07-EXACT.jsonl . BASE-07-MIN.jsonl
```
