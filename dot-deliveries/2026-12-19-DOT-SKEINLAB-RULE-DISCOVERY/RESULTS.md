# Card 0017 results

**VERDICT: NEGATIVE for a new elimination rule.** All 15 learned threshold clauses were refuted by exact protected edges, as were the two intentionally unsafe controls. The one initially clean but low-support abductive formula survived the three generic pools, then failed on a constructed optional edge. The existing 0012 exact control survived.

**SOURCE (logs/*-oriented.json).** The separately proved orientation-aware 2-opt sharpening certified 146 exclusions with zero protected edges. It recovered 93 cases missed by undirected 0013 D alone, but no additional case beyond the complete bounded 0016 primary pipeline. The novelty bar is not met. No predictive rule deleted an edge.

## Data and exact labels

| Pool | Scheduled | Retained | All edges | Cheap screens remove | Both leave open | Excluded | Optional | Required |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Public training pool | 2,100 | 2,071 | 96,348 | 67,423 | 28,925 | 1,720 | 10,806 | 16,399 |
| Seed-committed discovery pool | 525 | 510 | 23,727 | 16,653 | 7,074 | 502 | 2,413 | 4,159 |
| Constructed adversarial pool | 336 | 276 | 8,182 | 4,566 | 3,616 | 190 | 1,933 | 1,493 |

**SOURCE (DATA.md, logs/*-census.json).** Relabel-invariant fingerprint drops account for the scheduled/retained differences. No LP caps or malformed generated cases. Screened exclusions and strictly proved ones were checked against separate exact optimal-tour labels. DP counts exact optimal oriented tours; a forward prefix and reversed disjoint suffix count tours through an edge, with factor two for unconditioned orientations only. Root-edge contributions are the optimum counts with that last endpoint. Sum of all edge counts equals n times the number of undirected optimal tours. Direct enumeration and penalized-avoid pinned DP checks on fixed representatives agree (counts in the census logs). No optimum-, tour-membership-, or exact-gap-derived variable entered features. The pinned LP also independently crosschecks fixed representatives when it reaches an optimum; exact checkers priced all selected bounds.

## Statistics and abduction

**SOURCE (STATS.md).** Exclusion AP with equal instance weight: sparse controls 0.5854 → all fits 0.5901; boosted controls 0.7235 → all fits 0.7115. Neither full fit model improves the top-10% proof-order proxy on this split. No external validation or deployment claim. Optional/required class results and random/permutation controls are reported separately.

**SOURCE (FROZEN-RULES.json).** 2,534 clauses across five relational shapes. The shortest-empirical abducer found six two-literal explanations for 1,396 subtrain exclusions, no one-literal explanation and 1,390 unexplained relative to that grammar. Existing exact 0012 independently supplies 22 subtrain witnesses (not statistically derived). Those six are edges, not six assumed-independent replicates.

**SOURCE (logs/targeted.json, logs/targeted-detail.json).** The same ultrametric-rank/reduced-cost formula fired on 7/6/0 true exclusions in the public/committed/adversarial pools, with zero protected examples there. The targeted search changed just c(0,2) from 9 to 12 in a public training near-miss. For the target (3,4), both ranks shift upward (minimum normalized shift 1/8), the exact LP reduced cost is +1/2, and both forced and avoiding optima are 190. The edge remains open after the cheap screens and is optional. Independent exhaustive enumeration of the 10-city case agrees. Report includes both tours, the exact LP price and the full matrix. No rule was retuned.

**SOURCE (RULES.md, logs/*-counterexamples.json).** The strongest selected mixed clause, Gabriel+positive reduced cost, was wrong on one protected public case; it happened to make four correct predictions on the concealed pool. That does not revive it. All three rule tables retain first exact counterexamples and the existing-rule controls. The native Hoey five-point example separately refutes “not Delaunay ⇒ excluded”; see PROOFS.md for its narrower scope.

## Exact geometric/relational sharpening

| Pool | Checker-verified oriented | Beyond undirected D | Already closed by full prior primary | Protected erroneously closed |
|---|---:|---:|---:|---:|
| Public training pool | 90 | 57 | 90 | 0 |
| Seed-committed discovery pool | 28 | 23 | 28 | 0 |
| Constructed adversarial pool | 28 | 13 | 28 | 0 |

**SOURCE.** First credit in the bounded prior pipeline: G 15, S/H-opt 19, rerun-lp 98, rerun-tree 14. This is a replay with recomputed exact controls, not a formal claim that the existing bounded implementation subsumes the oriented proof on every matrix.

**INFERENCE (PROOFS.md).** The orientation-aware rule is an interpretable exact sharpening of the relaxed witness motif and a genuine distinction from D’s loss of orientation. The statistical model did not deduce it. Known local-elimination witness logic and uncapped exact continuation subsume it. No sample showed a gain over 0016 primary, so do not integrate it as a new closure rung on this evidence.

**SOURCE (logs/exact-tests.log, logs/mutation.log, logs/exact-guards.log).** Four targeted groups passed; checker rejected every stale/malformed/tied case expected to be refused. All 12 refusal deletions and 6 semantic weakenings produced an erroneous acceptance on a targeted control. Both exact modules pass the pinned token guard, import-closure and source binding in scratch. Statistical and fit code is deliberately floating-point and inert, outside SkeinLab’s exact module paths.

**PROPOSED.** Keep the targeted “one-cost perturbation” control and the orientation checker as a research comparator. For a future experiment, protect against ceiling effects by ranking for *proofability conditional on incumbent and exact screen state*, with certificate cost and a predefined work cap. A topology or geometry that nominates a cutoff is useful only if its exact margins close something cheaper than the existing proofs. Use independent custodian and a fresh design before any formal claim.

**SOURCE (logs/final-audit.json).** Independent preexisting 0012 checker replay: 41 control firings accepted. All 146 oriented receipts also passed separate forced/avoid conditional DP checks: the avoiding optimum equals OPT and the forced optimum is strictly greater.
