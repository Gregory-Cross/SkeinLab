# Card 0036: potential-shift falsification gate

**Verdict: 11/22 locked rule identities refuted.** Five newly confirmed refutations: base `multi-07` and the expanded unrestricted `any-02`, `any-05`, `any-06`, `any-08`. 3 previously nonvacuous rules passed this finite budget, 6 are structurally vacuous on the tested widths, 1 originally vacuous rule had an exact non-hit, and 1 remain unresolved. **Delivery status: SEALED.**

**SOURCE:** The clearest new counterexample is expanded `any-02`: it fires on edge `(3,4)` in an eight-city instance where the optimum is unique and requires that edge. Exact forced optimum is 77/2; exact avoiding optimum is 81/2. The score is −3640. Proof and denominator-cleared native score are in the independent gate audit. A fit firing can therefore discard a required edge, not just break ties. Base `multi-07`, the last old base survivor, also fails: an exact Isomap ordering and fitted-wheel support check give scores (3891, 3072) on optional edge (0,3), n=7, with both conditional optima equal to 15.

## Locked-rule gate, original T0 panels

| Arm | Rule | Result | Valid matrices tested in main gate | Exact protected-edge assessments |
| --- | --- | --- | ---: | ---: |
| base | multi-01 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | multi-02 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | multi-03 | refuted | 4,920 | 0 |
| base | multi-04 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | multi-05 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | multi-06 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | multi-07 | refuted | 4,920 | 0 |
| base | multi-08 | structurally vacuous on n≤9 | 4,920 | 0 |
| base | any-02 | refuted | 4,920 | 0 |
| expanded | multi-01 | refuted | 4,920 | 0 |
| expanded | multi-02 | finite survivor, previously nonvacuous | 37,749 | 233,062 |
| expanded | multi-03 | exact non-hit, originally vacuous | 37,966 | 236,233 |
| expanded | multi-04 | unresolved exact emitter | 4,920 | 0 |
| expanded | multi-05 | finite survivor, previously nonvacuous | 37,846 | 233,850 |
| expanded | multi-06 | refuted | 24,557 | 107,993 |
| expanded | multi-07 | refuted | 4,920 | 0 |
| expanded | multi-08 | refuted | 23,549 | 97,171 |
| expanded | any-02 | refuted | 36,329 | 221,571 |
| expanded | any-03 | finite survivor, previously nonvacuous | 36,999 | 316,694 |
| expanded | any-05 | refuted | 29,794 | 244,886 |
| expanded | any-06 | refuted | 30,944 | 165,124 |
| expanded | any-08 | refuted | 23,669 | 98,388 |

**SOURCE:** The 948 tiny + 512 random cases use the original identified costs and exact labels. Counted matrices are valid shifts before the per-rule stop; the exact protected column counts actual finite rule contexts, not inferred labels alone. A zero in the last column is not a pass. The fixed witness and structural proofs are separate evidence. The legacy numerical proposal run reached its time cap (4,502 admissible proposal matrices per rule). Its newly discovered base witness was confirmed with independent exact algebraic bounds, but numerical no-hits do not count as survival. The expanded `multi-04` exact-tree supplement also timed out; its 1,092 written case rows do not resolve that rule.

## Keep the unrestricted control beside multi-fit

| Fixed original prediction set | Base any-fit / multi-fit | Expanded any-fit / multi-fit |
| --- | ---: | ---: |
| Original locked prefixes | 283 / 283 | 317 / 310 |
| Original finite survivors | 31 / 31 | 201 / 190 |
| After deleting refuted choices only | 232 / 232 | 106 / 182 |
| After requiring nonvacuous exact finite gate survival | 0 / 0 | 52 / 74 |

**SOURCE / INFERENCE:** These are unions of old hard-E prediction rows on the unchanged development tape, not positive rules or fresh selected portfolios. The two locked prefixes are distinct; after filtering, the unrestricted prefix need not dominate the multi-fit prefix. No survivor is permitted to prune without a separately checked certificate.

## Applicability, permanence and review framing

**SOURCE:** On the unshifted tiny panel, 302 of 948 instances are discrete by weighted colour refinement; on the random panel, 494 of 512. Independent enumeration found actual nontrivial automorphisms for all 646 tiny and 18 random nondiscrete cases. The 11 landscape-dependent expanded locks abstain there; see the named ID and permutation records. This coincidence on the panel is not a general equivalence between nondiscrete refinement and symmetry. Expanded tropical-only any-03/05 apply to all 1,460 original cases. The old base locks are applicable everywhere in the old numerical replay, but six have a structurally impossible atom at these widths.

**SOURCE / INFERENCE:** Curvature kNN is the complete graph when n≤9: its edge flag and degree-max column are constant. That is why expanded multi-08 does not earn a second varying fit on this corpus and why six base thresholds cannot fire even after an admissible shift. This does not rule out those thresholds at n≥10.

**SOURCE:** The five permanent optional-edge controls replayed: the existing n=5 and n=8 counterexamples plus SkeinB2’s multi-06, multi-07 and multi-08. The original random `huntpot` reproduced 3,155 legal shifts, 15,775 evaluations, and one multi-08 hit. The two explicit shifts of the published n=8 common base separately reproduce the other identities. Keep all five as pre-lock fixtures, not optional demonstrations.

**SOURCE (0033 review F1/F2):** The earlier 96/100 (92/96 distinct) is the forced-subtour checker’s certificate yield on the fits’ targets, not evidence that those two rules hold; both have refutations. Rejoining the typed R2 evidence with the original labels measured zero O and zero R, including flagged union E/O/R = 65/0/0. This was recorded as measured counts, not inferred from fields absent in the original schema.

## Original full re-search: exact input boundary

**SOURCE:** The original search was rebuilt, not approximated from the previously locked 22. All five sealed development inputs (T0 bench, context, legacy feature tape; T5A and T5B feature tapes) matched byte for byte. Both ungated runs reproduced the original ordered rule lists, hard-E counts and all search-budget counters. The gated rerun kept the original alphabet, candidate ordering, coverage masks and greedy selector, but inserted the exact orbit gate before locking.

| Restored arm | Candidate bank | Exact generic gate | New any-fit rules / hard-E coverage | New multi-fit rules / hard-E coverage |
| --- | ---: | --- | ---: | ---: |
| Base | 126 | 126 withheld by the generic emitter; separate exact old-rule crosswalk below | 0 / 0 | 0 / 0 |
| Expanded | 101 | 14 refuted, 41 finite-clear, 46 unresolved | 3 / 128 | 3 / 128 |

**SOURCE / INFERENCE:** The original expanded single-process call hit its 420-second wall cap after 1,390 logged cases. A separate four-worker replay then completed all 1,465 cases (the original 1,460 and five tagged permanent obligations) at the same per-candidate scientific budget and first-hit order. Physical post-hit shard work is not counted as scientific budget. Exact development bitsets were restored for all 101 candidates and checked against the typed protected rows before using the original greedy shortlist. Independent coverage recount agrees: both newly selected expanded lists cover 128 hard-E edges; they are not identical. There is no observed incremental coverage benefit from requiring two active fits under this budget.

The generic gate's base emitter cannot evaluate all needed features, so it locked nothing. This is not a claim that 126 rules are false: the separate canonical atom crosswalk records exactly proved old refutations and vacuities where they transfer. Likewise, finite-clear means only that the frozen attempts found no exact firing on protected edges. It is not a pruning certificate.

The sharded replay reproduced all 1,390 logged serial-prefix records and all seven first-hit witnesses. The expanded survivors each exhausted 42,417 proposed shifts, with 37,162–38,470 valid. The 83,349 physical post-hit attempts were discarded before canonical budget accounting (2,568,441 retained). All 14 generic kills (seven optional and seven required) passed a separate exact label/transport and native-score check. The any-fit portfolio selected 001/005/021; multi-fit selected 020/005/021. The shared old multi-03 signature is still originally vacuous on unshifted fixed cases, so is not counted among the three meaningful original finite survivors.

**PROPOSED:** Keep the gate in front of rule locking, with exact failure receipts and an unresolved state for unsupported emitters. Focus the next search on active cross-family quantities that survive vertex-potential perturbations; never infer a certificate from a no-hit result.
