# Card 0068: certificate-only local edge deletion

**SEALED · Verdict.** The known, strict third-city 2-opt rule is sound and **already implemented in SkeinLab**. On the frozen 0045 originals it certifies **983 of 7,514** truly excluded edges (zero protected firings). A stronger, still three-star test certifies **1,489 of 7,514**. Keep the existing simple check as a cheap front-end. Don’t add a second 2-opt module or use multi-01 or multi-04 for deletion. The stronger test is a prototype, not a default: it took about **16 ms per ten-city matrix**, versus **0.22 ms** for the simple rule, and a cheap forced-LP lower certificate still closes **2,216** edges it misses.

## 1. The exact certificate

**SOURCE [J1–J3, S12, S64].** The strict covered 2-opt rule is known. The two pinned SkeinLab exchange modules already implement the full-coverage predicate and ascending default witness order. The results here concern a fresh exact replay on the 0045 schedule, not novelty or an installation. See [REFERENCES.md](REFERENCES.md).

**INFERENCE · JV rule.** Work on a complete symmetric instance with exact costs, no prescribed edges other than the tested mark, and at least four cities. For edge `ab`, certify only if there is a witness `r ∉ {a,b}` such that for every `x ∉ {a,b,r}`,

```text
c(ab) + c(rx) > max(c(ar) + c(bx), c(ax) + c(br)).
```

The witness is `r`; the checker reads the labeled incident stars of `a,b,r` from the original costs, not from a fit, and recomputes every contrast and the minimum margin. It checks the distinct in-range endpoints/witness, exact integer numerators at a common denominator, complete rows and agreement on their shared entries. The certificate’s recorded minimum must match and be strictly positive. In the replay the input graph and stars are supplied by the fixed matrix, not accepted on an unbound claim from the proposer. A negative answer or missing witness leaves the edge open. Witness search scans city IDs; that only selects a certificate, not a rule premise.

**INFERENCE · Proof.** A tour through `ab` visits `r` and must use at least one edge `rx` to a city outside `{a,b,r}`; using both `ra` and `rb` would close an impossible proper three-city cycle. Deleting the disjoint edges `ab,rx` leaves two paths. Exactly one of the displayed pairings (besides restoring the original edges) gives a single Hamiltonian cycle. Both are strictly cheaper, so the legal pairing is cheaper and omits `ab`. Therefore no optimum uses it. The argument does not assume metric or nonnegative costs, and equality is never enough. Vertex potentials cancel because every compared sum contains each of the four vertices once. Positive scale multiplies each margin and preserves its sign.

## 2. How much can the same three stars prove?

**INFERENCE · Separate arm MAX3.** Keep the same visible stars for a *fixed* witness `r`. Unseen costs are precisely the edges among the other cities. Fix an unseen-edge pattern `H` used by a tour, not its costs. In a marked tour these hidden edges form a spanning linear forest on the other cities, including singleton paths. It has at most two path components: fix the cyclic order of `a,b,r` up to reversal, and the gap `a,b` must be empty; at most one hidden path occupies each other gap. Each such forest is realized by some marked tour on a complete graph. In each pattern, let `m1(H)` be the cheapest visible cost with the mark, and `m0(H)` the cheapest visible cost without it, holding the *same hidden edges* fixed. Require `m1(H) − m0(H) > 0` for **every** such pattern. Test every witness city independently; the same witness must cover all patterns.

**INFERENCE · Finite obligations.** For a path with endpoint pair `x,y`, the attachment cost in the gap `i,j` is `min(c(ix)+c(yj),c(iy)+c(xj))`; a singleton has `x=y`. If the gap is empty its cost is `c(ij)`. No interior length is used. Generate all possible endpoint patterns for one or two paths: one singleton only if there is only one hidden city; one non-singleton can absorb all other hidden cities; with two paths, take two paired endpoint pairs, a singleton plus a pair, or two singletons only if those are all the hidden cities. Every feasible pattern comes from a forest (place the unused vertices inside a non-singleton path); every such forest gives exactly these attachment options. The proposer parks paths in distinct gaps; the independent checker enumerates small contracted cyclic orders and both path orientations. It classifies the mark by the actual anchor edge, refusing ties and wrong minimum statements. At n=10 there are 231 endpoint patterns per witness. The exact certificate carries the witness and verified uniform positive margin. Its checker never imports proposer code.

**INFERENCE · Safety and maximality, with scope.** A matching avoiding completion preserves the hidden edge set of each marked tour, so no unseen edge affects the cost improvement. Conversely, if a pattern with `m1 ≤ m0` exists, pick an actual hidden forest realizing it, set its unseen edges to a large negative `−M` and every other unseen edge to `+M`. Choose `M` larger than any visible cost difference between two tours. Every distinct hidden usage then pays at least `M` more in hidden cost than this forest, and an optimum containing the mark exists. Thus MAX3 is the strongest safe decision from those three fixed stars **against arbitrary signed completions**. For positive integer metrics the same obstruction applies to a uniformly cost-addition-invariant decision: on integer stars take integer hidden costs and add a large common integer to all costs so all triangles are strict; labels do not change. Without that invariance, fixed numeric metric stars can impose additional bounds on the hidden entries. No optimality claim for methods using several witness stars jointly, specialized metric information, fits reading the whole matrix, or different kinds of certificate.

**INFERENCE.** JV implies MAX3 for the same star: a legal exhibited JV swap changes only visible edges, so it is also a strictly improving alternative in the original tour’s hidden pattern. MAX3 can choose a different reattachment for different patterns; it need not find a covered direct 2-opt move. Its margins also cancel potentials: every visible-cost difference compares entire cycles with exactly the same hidden usage, so the visible differences receive identical offsets. The exact frozen replay asserts JV is contained in MAX3, no label enters either proposer, and neither accepts an optional edge.

## 3. Replay of historical protected targets

**SOURCE.** [WITNESSES.json](WITNESSES.json) gives each recoverable target with its literal or transported status, exact forced/avoiding costs and both decisions. A separate literal unoriented tour enumeration verifies both optima of every named target, and the full 0041 public inputs are checked by both subset DP and independent literal enumeration. Key rows:

| Historical target | n, edge | E/O/R | Exact with / without | JV and MAX3 |
|---|---|---|---:|---|
| 0036 base multi-03 permanent (also base any-02) | 5, 01 | O | 9 / 9 | Open |
| 0036 base multi-03 / any-02 shortened potential | 5, 01 | O | 21 / 21 | Open |
| 0036 base multi-07 | 7, 03 | O | 15 / 15 | Open |
| 0036 expanded any-02, minimized shift | 8, 34 | R | 77/2 / 81/2 | Open |
| 0041 invariant any-08 test-6-27 | 6, 35 | R | 3 / 6 | Open |
| 0054 base multi-04 | 10, 06 | R | 37 / 42 | Open |
| 0060 base multi-01 | 10, 06 | R | 47 / 52 | Open |

**SOURCE / INFERENCE (boundary).** The 50 listed marked checks include 24 literal 0036 rows (with explicit aliases, pre-minimum shifts and minima) and 16 full-lock witness **identities** replayed on exact original orbit representatives. The complete shifted vectors for the 16 identities are not in the named public recheck ledger. We recovered the exact base of candidate-092 as random n=8 draw 41, by matching the published original cost-ID encoding; the other representatives were in published base-vector fields. We make no claim to reproduce their historical fitted scores or exact shifted inputs. The rigorous potential/scale transport proves the new decision at the unpublished shift too. The 0041 release names one exact required firing and the five permanent controls; its individual old fitted firing ledger is not public. We scanned **all 157 original records** (152 regenerated, five named permanent contexts), covering **1,074 protected case-edge exposures** with no JV or MAX3 protected firing, including any unnamed old firing on those inputs. The 0068 replay also includes both of 0041’s named n=6 sign-cell contrast matrices. The stronger checker was additionally compared against literal uncompressed hidden fibers at **6,750** marked-witness checks from 153 of those tiny records. No private archive, historical fitting script, or held-out source was used.

## 4. The frozen 0045 panel

**SOURCE.** From the exact seed and loop in 0045, regenerated 240 originals and 1,920 shifted matrices. The original fit domain admits **607** rows including all zero shifts, and refuses **1,553** for negative costs. JV was executed directly on every legal row; its chosen witness and gain agree with the exact potential/scale transport on every edge. The 240 originals are the measured MAX3 population with 12 additional direct prespecified shifted spot checks; the remaining legal MAX3 scores are transported, not rerun. The historical E/O/R mass **19,136 / 3,731 / 4,448** on 27,315 legal case-edge exposures was reproduced independently. Transformed rows are repeatedly observing the same optimum label, not independent trials.

| Cohort | Originals | True E on originals | JV E | MAX3 E | Legal rows, incl. originals | JV E exposures | MAX3 E exposures |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ordinary | 80 | 2,739 | 594 | 764 | 231 | 1,704 | 2,215 |
| Tie-rich | 80 | 2,424 | 355 | 497 | 93 | 414 | 575 |
| Manhattan | 80 | 2,351 | 34 | 228 | 283 | 117 | 820 |
| **Total** | **240** | **7,514** | **983** | **1,489** | **607** | **2,235** | **3,610** |

**SOURCE / INFERENCE.** Both arms had **0 O and 0 R** firings on all 8,179 legal protected exposures (3,286 on the originals); **506** original exclusions are additional under MAX3. These are separate from the proof of soundness, which needs no statistical inference. The strict comparison is weakest here on Manhattan points, not a statement about other metric inputs.

| Same 27,315 legal case-edge positions | Verified E | Verified O | Verified R | Unresolved E/O/R |
|---|---:|---:|---:|---:|
| JV, executed | 2,235 | 0 | 0 | 0/0/0 |
| MAX3, executed on originals and exact transport | 3,610 | 0 | 0 | 0/0/0 |
| Historical base multi-01 (0045) | 76 | 0 | 0 | 0/0/0 |
| Historical base multi-04 (0045 plus only the exact 0054 correction) | 0 | 0 | **1** | **179/0/0** |

**SOURCE / INFERENCE (comparison limits).** The fit counts are read from 0045 and the independent 0054 interval proof, not approximated or recomputed. The one formerly unresolved R became a confirmed bad firing. The 179 unresolved E exposures are not verified hits or verified misses. The 0060 counterexample’s vector is not one of these 2,160 raw submitted matrices; its refutation does not retroactively add a 0045 hit. The public delivery does not carry the old per-row firing tape, so the table compares aggregate counts, not set containment. The 76 are finite true-E firings, not proof of a safe rule; cross-cohort correlation is not a rate estimate. There is no matched timing for those fits.

**SOURCE · Timings.** Same cloud interpreter, first run and fresh second run. Median combined propose-plus-check on the 240 originals: **0.217 / 0.221 ms (JV)**, **16.053 / 15.827 ms (MAX3)**, respectively. Warm same-process MAX3 topology tables are shared across matrices; the independent width-10 checker table took **12.4 ms** to build once in a separate process. For the 607 legal executed JV rows, medians were **0.206 / 0.201 ms**. Setup of instance arrays and truth-oracle work are excluded; all returned certificates are replayed in these timings. See TIMINGS.json and TIMINGS-REPLAY.json for integer nanoseconds, counts and per-matrix measurements. No cap was reached. This is one author implementation on this workload, not a comparative speed theorem.

## 5. What a forced bound catches

**INFERENCE (exact lower certificate).** For `x_ab=1` in the degree-and-box LP, sum each vertex’s independent minimum incident cost at degree two, including the forced edge at its endpoints, and divide by two. At nonendpoints, bounds `0 ≤ x_e ≤ 1` give at least the sum of the two cheapest incident costs; at endpoints the forced edge is paid plus at least the cheapest other edge. Each fractional edge is counted at both ends, so the sum divided by two lower-bounds even the **forced subtour LP**. This is a usable lower certificate, not an LP optimum calculation. We compare with a priced optimum tour as available incumbent in this audit, not an assumed deployment incumbent.

**SOURCE · Separating case.** 0045 ordinary original **0**, target **01**, is the first observed LP-certified miss of both star arms. The ten degree terms are `24,21,2,7,16,5,6,3,5,5`, summing to **94**, so the forced LP is at least **47**. The tour `0,3,9,4,6,1,2,7,8,5,0` costs **40**. Independent enumeration gives exact marked/avoiding optima **54/40**. Both star arms leave 01 open, so this is a strict LP exclusion they miss, not an undecided or tied example. The full cost vector and finite terms are in EVIDENCE.json.

**SOURCE.** On the 240 originals the degree certificate alone closes **3,320** edges: **2,525** beyond JV, **2,216** beyond MAX3. Conversely, JV certifies **188** edges without a strict degree certificate, and MAX3 certifies **385**; they may or may not also be closed by the *optimized* forced subtour LP. No coverage or dominance claim about the full LP follows from this one exact lower bound.

## 6. Recommendation and replay

**PROPOSED.** Keep the existing JV certificate available for cheap early exclusions. Do not duplicate it; this new evidence is a cohort comparison. Keep LP/dual certificates separate and use them for hard leftovers. MAX3’s 506 additional original hits are real, but its median measured cost was roughly 74× JV and its incremental overlap with the integrated wider exchange pipeline was not tested. I would use MAX3 as a reference or targeted fallback, not put it in the default loop before a matched incumbent-and-certificate comparison against the actual pipeline. Do not repurpose either refuted fitted predicate as permission to delete. A fit can prioritize proof attempts, never replace a checker.

**SOURCE.** The replay code is deliberately bounded to the named n ≤ 10 test. To reproduce in empty cloud scratch, copy the five `.py.txt` postimages as `.py` with the same basenames. The cost-ID reconstruction (first two commands) is optional. Run:

```sh
python -B recover68.py WITNESS-EXCERPTS.json WITNESS-INPUTS.new.json
cmp WITNESS-INPUTS.json WITNESS-INPUTS.new.json
mkdir fresh
python -B replay68.py WITNESS-INPUTS.json fresh
python -B audit68.py WITNESS-INPUTS.json
```

There are **18** named refusal probes (strict tie, corrupt marginal value, bad witness, incomplete or inconsistent rows, nonexact input and kind), and a genuine tied-versus-strict K4 control. These are refusal probes, not a claim that each deletion mutation of a production checker was tested. Both full runs were byte-identical for substantive evidence and panel/witness tables; measured nanoseconds naturally vary. All proof checks use integer comparisons or exact rational normalization; no fitted/emitter value was input. This is isolated cloud author evidence with no change to integrated modules, main, or the claims store.
