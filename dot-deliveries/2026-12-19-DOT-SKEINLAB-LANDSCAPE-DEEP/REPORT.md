# SEALED · Card 0074: the landscape gain does not survive the matched tie control

**INFERENCE (verdict).** Eight-start landscape features add **+0.00625 AP** over one best tour found at the same budget, clearing the frozen bar. They add **−0.00021 AP** after the baseline sees which edges occur in the same run's distinct equally cheapest tours. That stronger, label-blind control erases the gain. The LP and landscape combination also misses the two-way gate. Keep the observed tie information as a candidate cheap control; do not promote the landscape block to an independent signal or a deletion rule.

## What was measured

**SOURCE.** All new features saw only the fixed 0025 development cost matrices (6,360 graphs, 375,180 edge rows). Each score arm used the same W0 graph split, with only cheap-open edges in graphs having both classes (2,576 fit graphs, 57,058 edges; 607 separate development-comparison graphs, 13,660 edges, 4,934 excluded). The 120 n=16/18 graphs are feature checks only. The target E is “in no optimal tour”; optional and required are both protected. No B2 holdout, former holdout predictions or frozen 0072 test bank was opened. This experiment did not generate a new input graph.

**SOURCE.** C = 20 cheap attributes, F = the old 1,000-column catalogue, T = the exact four 0021 tie columns reconstructed from its pinned generator, P = the 11 0070 polyhedral columns. B encodes one cheapest observed walk endpoint, lexicographically on tied cycles. W carries distinct cheapest observed-endpoint membership count/share and number of those winners. Neither knows the global optimum. L is frequency, maximum witnessed basin share, distinct endpoint share, and cheapest observed containing endpoint cost; A, the agreement transformation, is separate. All B/W/L pairs for a given algorithm and k read **the same starts, exact improvement checks, and move tape**. T independently uses three nearest-neighbour starts, up to four strict improvements and one final neighbourhood snapshot (including final cheaper moves when present), not an exact tie counter. It was paid for equally wherever present.

**SOURCE.** Mean per-instance, tie-block AP with equal-total-weight ridge (train-only centring, aliases, missing treatment; fixed ridge .01). The same 2,000 paired stratified graph-bootstrap replicates produce all 95% bands. These bands describe this split with fits fixed, not simultaneous or out-of-family claims. Gate = at least 10% of baseline headroom plus positive lower limit. Historical F and F+all original landscape replayed **0.90551/0.95796**. Fixed within-graph label shuffles were 0.42188/0.42195 for matched B/B+L, and 0.42109/0.42154 with W; true scores were not near the shuffle. All arm shuffles and fits are in METRICS.json.

## Matched ablations

**SOURCE.** Mixed = the union of strict 2-opt and orientation-preserving one-/two-city relocations. Each kernel checked its last full neighbourhood, including after a potential cap. None of the 203,520 original-family walks capped.

| Eight-start contrast | AP before → after | Δ AP | Paired 95% Δ | Headroom spent | Gate |
|---|---:|---:|---:|---:|---|
| F+T+B → +L | .96829 → .97454 | +.00625 | [.00195, .01060] | 19.7% | pass |
| C+T+B → +L | .97040 → .97711 | +.00671 | [.00235, .01128] | 22.7% | pass |
| F+T+B → +W | .96829 → .98127 | +.01298 | [.00831, .01789] | 40.9% | pass |
| F+T+B+W → +L | .98127 → .98106 | −.00021 | [−.00243, .00165] | −1.1% | no |
| F+T+B+W+P → +L | .98307 → .98240 | −.00067 | [−.00287, .00123] | −4.0% | no |
| F+T+B+P → +L | .97306 → .97689 | +.00383 | [.00067, .00728] | 14.2% | pass |
| F+T+B+L → +P | .97454 → .97689 | +.00235 | [.00019, .00484] | 9.2% | no |
| F+T+P → +L (no B) | .96557 → .97136 | +.00579 | [.00217, .00901] | 16.8% | pass |
| F+T+L → +P (no B) | .96846 → .97136 | +.00290 | [.00106, .00511] | 9.2% | no |

**SOURCE.** C alone scored .86425, C+T .96079, F+T .96081. For mixed at eight starts, frequency alone over F+T+B adds .00520, the two basin-summary columns .00653, and pair agreement .00627; containing-endpoint cost alone adds −.00023. Giving both frequency and agreement adds only .00206 and misses the bar. With every start verified, agreement is the deterministic function `[h(h−1)+(k−h)(k−h−1)]/[k(k−1)]` of the hit count h; it changes the ridge model's basis, not the available observation. The basin summaries describe only sampled endpoints and are not a count of all local optima.

**SOURCE.** The table gives L's lift over the corresponding F+T+B arm by fixed budget; * indicates the gate passed. More starts give more move evaluations, not a free accuracy improvement.

| Move family | 1 start | 2 starts | 4 starts | 8 starts |
|---|---:|---:|---:|---:|
| Two-opt | −.00047 | +.00014 | +.00393* | +.00487* |
| Or1 | −.00023 | +.00146 | +.00202 | +.00244 |
| Or2 | −.00001 | +.00089 | +.00033 | −.00012 |
| Mixed | +.00050 | +.00379* | +.00522* | +.00625* |

**SOURCE.** On mixed 1/2/4/8 starts the medians were 1,410 / 3,102 / 6,486 / 12,690 proposed moves per comparison graph. At eight starts the respective medians were 3,078 (two-opt), 5,880 (Or1), 4,536 (Or2), 12,690 (mixed). Pure B ordering improved .70167→.77140 from one to eight mixed starts; pure negative frequency .70167→.90605. For mixed eight, candidate-checking and integer repricing inside C++ took a median 93 μs/graph (p95 225 μs); the common starts and trace I/O are outside that stopwatch. Separate Python extractions recorded B 8 μs, W 44 μs and L 75 μs medians; the separately executed Python T control was 833 μs. Do not add separately measured medians or infer deployment speed. DIAGNOSTICS.json and the archived clocks report actual work and component times.

**SOURCE.** The exact score-only DP places mixed eight at optimum cost in **603/607** graphs: 301/303 unique-optimum and 302/304 tied-optimum graphs. Every miss is by exactly one integer unit. Compared to one B, L adds .00633 on graphs where the optimum was found, .00733 on tied graphs, .00516 on unique graphs, and .00716 on the 306 comparable graphs restricted to edges outside B (no refit). On that same outside-B subset the lift after W is **−.00115**. Only four graphs miss optimum cost, too few for a separate conclusion about solver misses.

**INFERENCE.** This supports a narrower explanation than Card 0071 allowed: an observed best-tour/tie summary captures the useful ranking signal at this search budget. A single representative loses information; more than one observed tied winner is the better comparator. Neither the matched data nor the model identifies a causal source of hardness. Joint P and L improves on P, but does not clear the gate from both directions; there is no confirmed complementarity. Even without P, adding more than sampled tie information remains unestablished.

## Typed atoms and why scores still cannot delete edges

**SOURCE.** Reverse-by-label fails the raw mixed count summary in 5 of 15 first-family probes, and changes single-best membership in 2. The same probes under multiplication by 3 preserve those raw summaries. For a separate exact lane, order vertices by distinct sorted incident-cost multisets; reject ambiguous orders rather than tie by label. Fixed canonical seed and cap leave **5,941/6,360** admitted graphs; 12 first-family probes admit and 3 abstain. Fully canonical absence-count, basin and B atoms, and exact degree/cardinality atoms, matched their relabelled and scaled probes. No measured numerical P column was silently reclassified as an exact premise.

**INFERENCE (normal form).** With distinct row signatures, any relabelling gives literally the same canonically ordered matrix. Positive global integer scaling preserves the signature ordering and the sign/order of all move improvements, so the same canonical histories result. It also multiplies both terms of each normalized polyhedral excess by the same factor. Thus the partial atoms are equivariant on admitted, in-range inputs; absence does not mean exclusion from all optima. This is not full canonization on graphs with identical incident multisets.

**SOURCE.** The fit-selected conjunction was zero hits in eight canonical endpoints **and** normalized cardinality excess `>95/98`: 17 E/0 protected in fit, 3 E/0 in comparison. The same absence premise alone fired on 3,712 E **and 225 protected** on the comparison scoring cohort; the same cardinality cutoff alone hit 3 E and 2 protected. The best separately trained poly-only rule hit 2 E/0 protected; no nontrivial landscape-only threshold met the zero-protected training constraint. The extra comparison hit over that poly-only search is no practical difference; neither nonhit licenses deletion. RULE-COMPARE.json records all 50 tested conjunction/standalone candidates, with RULE-CONTROLS.json giving exact constituent ablations and the separate all-cheap-open diagnostic. The 0072 bench, grammar and rule design remained unchanged.

**INFERENCE (proved strict control).** A forced tour uses two distinct incident edges at each vertex, including the marked edge at its endpoints. Adding the cheapest permissible pair at each vertex and dividing by two is a lower bound because every tour edge is paid twice. Independently a forced tour pays its marked edge plus n−1 distinct others, at least the n−1 cheapest others. The maximum of these bounds still bounds every forced tour. If it is **strictly** above the independently repriced feasible tour, all global optima omit the mark; equality proves nothing. Division is unnecessary in the verifier: compare doubled integer quantities. No statistical threshold supplies this argument.

**SOURCE.** That elementary exact checker independently replayed every positive witness: first canonical start 38 certified compare E, best eight 44, of 4,934 cheap-open compare E across all comparison graphs, zero protected in either lane; training counts 117→189. There are 388 check passes across the split and two lanes, not 388 distinct exclusions; the weaker first-start certificates are included among best-eight certificates. Equality control was refused. This is an incumbent improvement under an existing kind of reasoning, not a new relaxation or a forced-subtour-LP result. No dominance over 0072 or the usual certificate pipeline was tested.

## Disposition

**PROPOSED.** Do not spend a held-out round on the rich landscape block. Carry W into the next cheap/tie comparator. If the owner wants a further test, freeze W versus single B at identical starts/attempts, plus T control, on genuinely harder graphs where the incumbent is often not optimal; score certified outcomes per equal checked work, as well as AP where labels are defensible. Keep the exact partial normal form as a way to *propose* small typed conditions, never as authority to delete. No prospective claim qualifies from this card under the frozen two-control gate.

**SOURCE.** Replayed cost slab and tape digests agree byte-for-byte. All 6,002,880 old landscape cells, 576 independently repriced walk transcripts (138,416 literal candidate checks across 15 families), 420 atom rows, and every archived true/shuffled AP have independent readback. Exact-rational AP vs numerical scorer gap ≤2.23e−16. See REPLAY.md, EVIDENCE.sha256 and ARCHIVE-MANIFEST.json. This is checked author evidence, not independent team acceptance, merge, or a live replacement for existing tests.
