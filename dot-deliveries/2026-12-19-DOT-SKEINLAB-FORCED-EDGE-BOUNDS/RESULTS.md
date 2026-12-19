# PASS: forced bounds closed 247 of 382; incumbents now limit 133 of 135 misses

**SOURCE.** The exact ladder proved **247 exclusions across 108 of 110 frontier instances**. No protected edge was excluded: all 3,052 optional and 3,432 required edges across the 660 labelled symmetric B1 instances were checked. The 135 residual labels are not all failures of the relaxation: **133** cannot meet the strict test against their current feasible tour even with the exact forced optimum as lower bound. Main and the claim pipeline are unchanged.

## Exact bounds on the same 382 targets

| Rung | Certified edges | Distinct instances | New edges at rung | Search + checker ms per new edge |
|---|---:|---:|---:|---:|
| T: forced 1-tree at stored penalties | 0 | 0 | 0 | undefined |
| G: forced bounded degree LP | 161 | 79 | 161 | 2.38 |
| S: full forced subtour LP | 239 | 108 | 78 | 7.12 |
| P: restricted signed odd-cut strengthening | 247 | 108 | 8 | 76.79 |

**SOURCE / scope.** S and P are exact optima of their stated relaxations here, with no pivot or separation cap reached. Every root and forced optimum passed exact primal-feasibility/duality evidence; S passed exact full min-cut separation and P also passed exact separation over its specified small-handle policy. P is not a full comb or full signed odd-cut LP. T is just the earlier stored-penalty screen, so zero on this frontier is expected, not proof that 1-trees cannot help. Fully optimizing forced 1-tree penalties over all degree potentials recovers the forced subtour LP; this run does not do that.

**SOURCE.** Exact conditional tour DP independently verified 306 distinct closures across the frontier and the prior 68-positive comparison panel. Independently reloaded and replayed all 813 serialized positive rung receipts from the reported original costs and full incumbent permutations. No positive issued on any protected instance. These are correlated cases on public discovery data, not independent confidence observations. Counts one or two apart would not distinguish policies; no random comparator. All claims of optimum here are labelled specifically “relaxation optimum” or “exact tour optimum.”

**SOURCE / INFERENCE.** For primary 382, incremental proposer + checking time was 0.171 s T, 0.382 s G, 0.555 s S and 0.614 s P. G had a further 0.703 s shared root setup across the full 660 instances, not included in the table. Each richer rung reuses prior exact work and its ms column divides incremental time by incremental closures, not full per-edge certificate cost. Dividing each incremental stage by all its positives instead gives 2.38 ms for G, 2.32 ms for S and 2.49 ms for P; cumulative G+S+P cost divided by all 247 P positives is 6.28 ms before shared setup and oracle checks. The warm solve and checker timing includes bound audits on misses, but excludes input load and independent conditional tour reproving. G buys the most reductions per measured marginal cost; S covers 78 more edges and reaches 29 additional unique instances vs G's 79. P certifies 8 additional edges, all on already reached instances. Nothing here guarantees solver speed or the best spending policy outside B1.

## Did bounds subsume the exchange results?

**SOURCE.** Same frozen cheap incumbent, on the disjoint named incremental panels only; earlier full populations not re-audited.

| Prior card | Prior positives | G also certifies | S also certifies | P also certifies |
|---|---:|---:|---:|---:|
| 0012 | 26 | 17 | 22 | 22 |
| 0013 | 32 | 26 | 27 | 27 |
| 0014 | 10 | 5 | 10 | 10 |
| Total | 68 | 48 | 59 | 59 |

**INFERENCE.** S and P reproduced every 0014 closure **on this panel**. Nine prior exchange exclusions (4 from 0012, 5 from 0013) are not covered by these bounds at the frozen incumbent. The techniques are complementary; cost-dual certificates do not generally dominate a local improvement argument. See [per-edge overlap](logs/overlap.tsv) plus subgroup totals in [outcomes](logs/outcomes.json). By-instance counts and the [instance ledger](logs/instance-counts.json) disambiguate concentration.

## Where the ladder runs out

**SOURCE.** [Residual ledger](OPEN-EDGES.md) separates the strict threshold gap U−LB from true relaxation gap OPT(force)−LB and incumbent gap U−OPT(avoid). Of 135 open cases, 133 have OPT(force)≤U. The remaining two have enough gap over U but no certified relaxation bound above it: one misses by 1 and the other by 1/2. Retrospectively, the best already-checked bounds exceed the exact avoid optimum on 381/382; with that optimum as a **separately constructed feasible incumbent**, 134 of the 135 residuals would be closable without strengthening the bounds. The oracle used to compute this diagnosis was not substituted as the experiment incumbent. Do not call those 134 new closures.

**INFERENCE (addendum A).** In the earlier B or D geometry, if an optimum contains e then it necessarily uses the uniquely uncovered B pattern or the D mark. Conversely, an optimum containing the pattern includes e. The missing pattern's incompatibility is logically equivalent to excluding e there, not a weaker proposition. A lower-bound witness gives a different way to prove the same exclusion, and a relaxation gap is distinct from the proof's logical strength. With exact forced optimum and exact global incumbent the strict test is equivalent to the label; with these rungs and cheap U it is merely sufficient.

## Verification

**SOURCE.** Certificate commit `41ec539dcb7ecda45972d1fc14e576fe41337ee7` before the Python implementation ran; data freeze `0950a6c9fbb5cf33de1be5e2a349c665128625ac`, then public comparison at 19:12:13–19:12:33 CT. Three predecessor seals verified. Linux CPython 3.13.5 targeted suite: 50 test passes plus one out-of-scope claims-index scan skipped. Exact synthetic parity prism: forced S=4 and P=5 against U=4, positive only at P. All 18 refusal deletions and 21 focused weakened-condition mutants changed behavior, with no unclassified crashes. The tests cover last dual row, every valid cut and tooth, signed cut RHS at e, multiplier sign, box term, exact terminal-tour link and strict ties. Checker import closure is itself and package init; both source bindings verified. No fresh look, Windows native verification of these new modules, whole project suite, stage gate or integration. Author evidence only.
