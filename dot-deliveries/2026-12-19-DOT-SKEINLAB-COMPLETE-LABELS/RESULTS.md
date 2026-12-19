# Card 0019 results

**VERDICT: No concealed pool met the primary hard-edge exclusion bar; exploratory optional-versus-required signal. Zero unknowns was not achieved.**

**SOURCE.** This is an outside author study, not an integration or gate result. All three distinct concealed discovery pools were evaluated with the models locked in commit `cea0ace3807eb0c5c1352a8315a3bd559734cc38`. The executed primary solver policy differed from the prospective policy (see [EXECUTION-NOTE.md](EXECUTION-NOTE.md)); the same actual policy was used for development and test pools. No concealed tokens were read before the frozen model and control choices.

## Exact label coverage

| Pool | Admitted | Normal reference optima | Every edge labelled | E / O / R / unknown on all originals | Unknown within cheap-open with known reference |
|---|---:|---:|---:|---|---|
| dev | 600 | 586 | 507 | 2,368,762 / 3,026 / 28,136 / 483,576 | 116,301 / 188,407 (61.73%) |
| id | 150 | 147 | 129 | 599,700 / 862 / 7,106 / 113,207 | 31,057 / 48,091 (64.58%) |
| size | 60 | 39 | 0 | 2,548,752 / 82 / 439 / 1,676,977 | 188,427 / 190,686 (98.82%) |
| family | 60 | 60 | 51 | 593,212 / 486 / 5,550 / 11,377 | 11,377 / 23,970 (47.46%) |

**SOURCE.** Development contains 600 instances, five times the 120 development cases in 0018, not five times all 160 cases. Failures were not replaced. The full original-edge denominator makes missingness look smaller than the cheap-open denominator; holdout scores condition on resolved sampled edges. See [DATA-RESULTS.md](DATA-RESULTS.md) for every family × size cell, attempts, audit refusals and timing. E/O/R retain their exact meaning conditional on the external solver evidence. Exact independent certificate replay and equal-price tour checks are separate, in [AUDIT-AGGREGATE.json](logs/AUDIT-AGGREGATE.json).

## Does the fit model improve ranking?

| Test pool | Primary: exclusion ΔAP [95% interval] | Exploratory: optional vs required ΔAP [95% interval] |
|---|---|---|
| id | 0.0077 [0.0060, 0.0098] | 0.0285 [-0.0027, 0.0572] |
| size | 0.0000 [-0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] |
| family | -0.0063 [-0.0131, -0.0022] | 0.1293 [0.0536, 0.1894] |

**INFERENCE.** The criterion is +.01 instance-equal AP and a positive lower paired interval. It is a screen, not a multiple-testing-adjusted claim. Power was limited even at nominal pool sizes: at paired SD .08, the planned lifts were .0183/.0289/.0289, and actual informative graphs were fewer. No size or family generalization is licensed by a descriptive positive cell. Reporting includes all ordered comparison arms, all 16 dimensions and every fit family in [STATS.md](STATS.md); [FITS.md](FITS.md) gives numerical costs and the limits of each proxy.

**SOURCE / INFERENCE.** The size-OOD score is particularly weak evidence: primary ranking used only 51 resolved hard sampled edges across 18 graphs, just three graphs with both classes. Optional-versus-required used four edges across four different graphs, so no graph had both classes. Equal AP there does not establish equal performance. Novel-family optional-versus-required is a promising but exploratory result on one test family; it is not a claim about excluded edges or a replicated effect.

**Symbolic tier.** Triggered by family / optional_vs_required. See [SYMBOLIC.md](SYMBOLIC.md).

## Restricted graphs: heuristic only

| Test pool | k=6 proved optimum preserved: fit / α / nearest / LP-ranked | Literal LP support |
|---|---|---|
| id | 129/147 · 139/147 · 40/147 · 139/147 | 61/147 |
| size | 16/39 · 24/39 · 1/39 · 24/39 | 0/39 |
| family | 51/60 · 44/60 · 21/60 · 49/60 | 33/60 |

**SOURCE.** Full k=6/12/24 tables, risk including finite losses and infeasibility, and resource costs are in [INEXACT.md](INEXACT.md). A missing restricted optimum is not counted as a negative or assigned a gap. Same k is not the same retained-edge count.

## Chronology and limitations

- dfs qa finished: 2026-12-19T02:57:00Z.
- seeds revealed: 2026-12-19T03:00:44Z.
- heldout features end: 2026-12-19T03:15:40Z.
- heldout eval end: 2026-12-19T03:16:07Z.

**INFERENCE.** Do not recycle these revealed pools as an independent test. To repair the protocol, attest actual process arguments before the first real solve and use fresh pools. For larger n, improve exact labels and solver completion before increasing the representation catalogue again. Target separate power on resolved hard exclusions and optional/required classes; the useful independent unit is the graph.

Private raw receipts and token reveals are separate from the public branch. See [PRIVATE-ARCHIVES.md](PRIVATE-ARCHIVES.md).
