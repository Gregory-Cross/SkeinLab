# Card 0075 · Eight hard-E holds were incumbent-limited

**VERDICT: PASS on the eight frozen marks (author evidence).** All **8/8** exclusions now have strict, independently replayed certificates. No stronger relaxation was needed. The old incumbent equalled the forced optimum on every mark, so **no valid lower bound could have proved any of them against that incumbent**. A single cost-only 3-edge move on B00 and 4-edge move on G03 lowered both incumbents. The cached 0073 subtour bounds then proved all eight. **PROPOSED:** use that cache again whenever a verified incumbent improves, before paying for another bound or another fit.

## 1. Reproducing the eight holds

**SOURCE (replay):** [0073 rung tags and reason codes](https://github.com/Gregory-Cross/SkeinLab/blob/f2a6882acd161a0bb796ceb2d9cc19dae6065903/dot-deliveries/2026-12-19-DOT-SKEINLAB-PROOF-REASON-PANEL/RUNG-TAGS.tsv) agree with [the exact replay](PROOF-RESULTS.json). All are E (absent from every optimum), cheap-open, all-zero eight-rung masks. The only cases selected are G03 and B00. Each costs vector is a positive integral strict metric on eight cities, and each retained mark occurs in 720 of 2,520 anchored unoriented tours on its graph. Literal enumeration and a separately implemented marked-bit subset recurrence agree on both conditional optima. The scoring oracle was not an input to the incumbent move, BOX proposer, or feature computation.

| Case / mark | Old U | Avoiding OPT | Forced OPT F | Forced TREE | Forced SEC | Forced COMB | Old U − TREE | TREE − OPT |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| G03 / 01 | 48 | 46 | 48 | 47 | 48 | 48 | 1 | 1 |
| G03 / 06 | 48 | 46 | 48 | 47 | 48 | 48 | 1 | 1 |
| G03 / 45 | 48 | 46 | 48 | 45 | 48 | 48 | 3 | −1 |
| G03 / 47 | 48 | 46 | 48 | 46 | 48 | 48 | 2 | 0 |
| B00 / 02 | 74 | 73 | 74 | 72 | 74 | 74 | 2 | −1 |
| B00 / 17 | 74 | 73 | 74 | 71 | 74 | 74 | 3 | −2 |
| B00 / 23 | 74 | 73 | 74 | 73 | 74 | 74 | 1 | 0 |
| B00 / 56 | 74 | 73 | 74 | 72 | 74 | 74 | 2 | −1 |

**SOURCE (replay):** TREE is the maximum over the pinned finite root/penalty pool, not the best over every possible penalty. Both SEC and COMB have old U − LB = 0 on every row, and LB − OPT = 2 on G03 and 1 on B00. The forced SEC primal/dual are exact. A marked tour has cost equal to SEC on each row, so every valid added comb-family row still allows a marked tour at that cost. This sandwiches the stated strengthened relaxation at SEC without re-enumerating comb rows.

**SOURCE (replay):** JV and MAX3 found no witness: below are exact probes of their pinned early-rejection scans, not invented numerical lower bounds. X2/X3 show the worst marked branch by “marked cost minus best tested neighbour cost”; zero is a tie and negative is not an improvement. The ledger includes each explicit blocking walk and neighbour. PROP reached an empty new deduction trace in both cases (4 existing cheap deletions for G03, 12 for B00). The original live-edge propagation does not exclude any of the eight.

| Case / mark | JV / MAX3 probes | X2 worst cost → best move (margin) | X3 worst cost → best move (margin) |
|---|---:|---:|---:|
| G03 / 01 | 9 / 10 | 48 → 48 (0) | 48 → 48 (0) |
| G03 / 06 | 6 / 6 | 50 → 50 (0) | 48 → 48 (0) |
| G03 / 45 | 6 / 9 | 48 → 48 (0) | 48 → 48 (0) |
| G03 / 47 | 6 / 6 | 48 → 48 (0) | 48 → 48 (0) |
| B00 / 02 | 8 / 13 | 74 → 74 (0) | 74 → 74 (0) |
| B00 / 17 | 6 / 7 | 74 → 75 (−1) | 74 → 74 (0) |
| B00 / 23 | 7 / 9 | 74 → 75 (−1) | 74 → 74 (0) |
| B00 / 56 | 7 / 6 | 74 → 74 (0) | 74 → 74 (0) |

**INFERENCE:** The failure type is the incumbent ceiling, not a forced subtour integrality gap. If F is the exact minimum over marked tours and L is any valid lower bound for those tours, L ≤ F = old U. Testing L > old U cannot work. Even adding every valid inequality would not change this. A failed universal local exchange rule is not evidence that the mark belongs to an optimum.

## 2. Smallest successful class in the frozen order

**SOURCE (measured):** From B00's original tour, distance-2 neighbours had best cost 74; distance-3 had best cost **73**, at tour **0–1–3–6–7–2–5–4–0**. From G03's original tour, distance-2 and distance-3 both had best cost 48; distance-4 had best cost **46**, at **0–2–3–7–6–4–1–5–0**. Tours are listed closed for reading, encoded without the repeated zero. Each selected tour avoids all four marks on its graph. There are 20, 96 and 302 distinct neighbours in the respective tiers; the path reconnection generator considered 56, 448 and 3,360 ordered reconnections before de-duplication. B00 did not enter tier 4. Labels and the mark did not enter the move selection. A later literal tour-neighbour check independently agreed, including the chosen canonical tie break.

| Case / mark | New U | Cached RC | Cached TREE0 | Cached TREE pool | New BOX | Cached SEC | First strict / positive margin | Nonzero dual fields¹ |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| G03 / 01 | 46 | 48 | 44 | 47 | 46 | 48 | RC / 2 | 9 |
| G03 / 06 | 46 | 48 | 44 | 47 | 46 | 48 | RC / 2 | 9 |
| G03 / 45 | 46 | 46 | 44 | 45 | 48 | 48 | BOX / 2 | 9 |
| G03 / 47 | 46 | 46 | 46 | 46 | 48 | 48 | BOX / 2 | 9 |
| B00 / 02 | 73 | 74 | 72 | 72 | 74 | 74 | RC / 1 | 12 |
| B00 / 17 | 73 | 73 | 71 | 71 | 74 | 74 | BOX / 1 | 11 |
| B00 / 23 | 73 | 73 | 73 | 73 | 74 | 74 | BOX / 1 | 12 |
| B00 / 56 | 73 | 73 | 72 | 72 | 72 | 74 | SEC / 1 | 10 |

¹ **SOURCE (receipt sizes):** Each receipt carries an eight-city witness plus this many nonzero y/u/z entries. The SEC first receipt for B00/56 uses 8 priced cut rows. RC carries a feasible unforced dual, not the primal or a claimed exact forced optimum. BOX carries no proper-subtour rows; its separately retained primal proves the displayed BOX value is optimal for that relaxation. “First” concerns the frozen order RC, TREE0, TREE pool, BOX, SEC; it does not minimize bytes or prove a mathematical minimality claim.

**INFERENCE (exactness):** Validate the witness as a Hamiltonian cycle and recompute its integer cost. For any forced tour, x_e=1, 0≤x≤1, degrees are two, and every nontrivial cut has at least two crossing edges. Use rational multipliers y for equalities, u≤0 for box upper bounds, and z≥0 for cuts. If their weighted column coefficients are ≤ the cost coefficients, multiplying by x yields a lower bound on every marked tour. For the unforced dual, retain the explicitly nonnegative slack on the marked column, so L = unforced dual value + that slack. For a forced 1-tree, every tour lies in the forced 1-tree set; path-exchange checks validate the cheaper relaxed tree under its stated penalties. Accept only L>U, never equality. The checker does not need to assert the avoiding tour is optimal. The best actual tours happened to attain the scoring optima on this panel.

**SOURCE (measured cost):** Standalone candidate coverage was RC 3/8, TREE0 0/8, TREE pool 2/8 (both overlap RC), BOX 5/8 and SEC 8/8. The first-class counts are 3 RC, 4 BOX, 1 SEC. On the first measured run, incumbent proposals cost 34.7 ms total; replaying all eight cached SEC duals with the new tours cost 4.6 ms total (median 0.40 ms). New BOX proposals plus full exact primal/dual checks cost 36.3 ms total before their 2.6 ms dual-only comparison checks. Summing the measured pieces in the frozen first-proof prefix gives 27.7 ms excluding incumbent search; this is an accounting estimate from the same run, not an end-to-end comparison of two separately instrumented production paths. [Timing log](PROOF-TIMES.json). These are eight-city author timings with cached input, not scaling or solver-performance claims.

**SOURCE (checks):** The first eight compact receipts replay without the private historical tape, and all eight BOX optima check. Both complete label census tables protect 22 R/O marks; none of the 16 original cheap exclusions or the eight new certified marks is protected. Sixteen named refusal tests pass; controls that weaken strictness, announced witness-cost agreement, or column domination accept their specific false receipts, so those three checks are live. [Audit log](logs/AUDIT-RUN.log). The more expensive universal X4 or finite branching certificates were not run: the escalation condition never held. This says nothing about their coverage elsewhere.

## 3. Case-matched catalogue comparison

**SOURCE (matching):** The [frozen matches](MATCHES.json) use only already-certified, original cheap-open E controls. Within each graph the distance prioritizes edge cost, then endpoint strict ranks, then endpoint tie counts. Across graphs it first minimizes the sorted 28-cost vector L1 distance and the old open-edge count difference, then applies the same edge match. The sample uses four distinct control edges per arm, with reuse. G03 had eight within-graph candidates and B00 two. Only four matrices were needed across both arms.

| Mark | Within graph control | Other graph, same family control |
|---|---|---|
| G03/01 | G03/04 | G16/35 |
| G03/06 | G03/04 | G16/35 |
| G03/45 | G03/12 | G16/05 |
| G03/47 | G03/12 | G16/05 |
| B00/02 | B00/15 | B04/15 |
| B00/17 | B00/47 | B04/02 |
| B00/23 | B00/47 | B04/15 |
| B00/56 | B00/47 | B04/02 |

**SOURCE (cost-only measurements):** [Column table](MATCHED-COLUMNS.tsv) gives the signed median and negative/tie/positive/missing counts for all 1,122 columns. [Family table](MATCHED-FAMILIES.tsv) covers all 100 schema groups, including the 0071 derived pyramidal proxy. The input process saw four anonymous matrices, no proof outcome or exact labels. 0070's 33 columns occur **once**, in 0073's 52-column layer. No proximity/symmetry/ordered-class search or landscape arm reached its defined cap. Four landscape columns have missing entries because no sampled terminal tour included the mark for a particular move family; these were not imputed. Coordinates were consistently unavailable for the historical 0025 emitters.

| Layer | Groups | Columns (complete in each arm) | All eight strict, within | All eight strict, between |
|---|---:|---:|---:|---:|
| Historical 0025 | 70 | 1,000 (1,000) | 3 | 118 |
| 0073 cheap, graph, legacy fit | 3 | 19 (19) | 0 | 1 |
| 0070 polyhedral, tropical, algebraic | 9 | 33 (33) | 0 | 2 |
| 0071 proximity, landscape, symmetry, ordered-distance | 18 | 70 (66) | 0 | 4 |
| **Total** | **100** | **1,122 (1,118)** | **3** | **125** |

**SOURCE (illustrative contrasts, miss minus control):** Within-graph only, the three all-eight signed fields are related MDS angle-cosine summaries. They do not maintain that direction in cross-graph matches. A 0070 subtour dual cut-price field is lower in 8/8 cross-graph pairs but only 1/8 within-graph pairs, the other seven tied; the LP lower marginal likewise does not replicate its within-graph pattern across graphs. A tropical rank-4 landmark residual is tied in 6/8 in each arm; an algebraic rank-2 SVD residual has opposite median signs. The 0071 mixed local-walk terminal frequency is higher for misses in 6/8 within and 7/8 cross-graph pairs, and tied otherwise. It describes tendency to occur in sampled terminating tours, not a marked optimum. Symmetry edge-candidate fractions are tied throughout. Distance-to-class signs depend on arm (e.g., Kalmanson edge excess median −0.014 within, +0.029 cross). G03/47 and B00/23 have exact same-graph cost/strict-rank matching; B00/23 even matches endpoint ties exactly, yet the control was proved by X3 and that mark was not.

**INFERENCE:** No column has the same strict direction for all eight in *both* arms. Of the 1,122, 446 are constant within each of the two miss graphs; cross-graph differences on those can characterize graph choice, not the failed edge. Between-graph controls often used TREE/SEC, whereas within-graph controls here used X2/X3; the treatment also pools two graphs and reuses controls. The differences are useful descriptions of this proof policy, not inferential effect sizes, a new transferable ranking, nor proof that the feature catalogue has no predictive value. No model selection or tuning was done.

## 4. Integration decision

**PROPOSED:** Separate *bound verification* from *threshold comparison*. Store a checked forced bound (with instance hash, mark identity and constraint conventions) even when it has not yet excluded the mark. When a checked cheaper tour arrives, immediately retest cached certified bounds (cheap RC first, then existing stronger receipts). Keep the new actual tour and strict comparison in the close receipt. This is monotonically safe: a lower incumbent cannot invalidate an existing exclusion, and the stronger cached SEC is already available on these eight. BOX remains a possible zero-cut option when no SEC tape exists, but here a fresh BOX solve did not buy any additional closure over cached SEC. Do not promote any observed feature here to a gate or scheduling rule.

**INFERENCE:** The cheapest lesson is operational rather than a new theorem: checker-verified incumbent repair fixed the failure while the expensive proof arithmetic stayed the same. The four-edge move mattered for one incumbent under precisely this single strict move rule; there is no claim that wider moves are required on all graph families or that no other cheaper incumbent method would find these tours. This report changes no SkeinLab production code or held-out result. See [sources and scope](REFERENCES.md) and [replay](REPLAY.md).

